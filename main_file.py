import glob
import os
import sys
import time
import random
import numpy as np
import cv2

try:
    sys.path.append(glob.glob('../carla/dist/carla-*%d.%d-%s.egg' % (
        sys.version_info.major,
        sys.version_info.minor,
        'win-amd64' if os.name == 'nt' else 'linux-x86_64'))[0])
except IndexError:
    pass

import carla
from carla import VehicleLightState as vls

actor_list = []
im_width = 640
im_height = 480

def process_img(image):
    i = np.array(image.raw_data)
    i2 = i.reshape(im_height, im_width, 4)
    i3 = i2[:, :, :3]
    cv2.imshow("", i3)
    cv2.waitKey(1)
    return i3/255.0


try:
    client = carla.Client("localhost", 2000)
    client.set_timeout(5.0)
    try:
        world = client.get_world()
    except RuntimeError as e:
        print("Error connecting to CARLA", e)
    blueprint_library = world.get_blueprint_library()

    car = blueprint_library.filter("model3")[0]

    spawn_point = random.choice(world.get_map().get_spawn_points())

    vehicle = world.spawn_actor(car, spawn_point)
    vehicle.apply_control(carla.VehicleControl(throttle=1.0, steer=0.0))
    actor_list.append(vehicle)

    cam_bp = blueprint_library.find("sensor.camera.rgb")
    cam_bp.set_attribute("image_size_x", str(im_width))
    cam_bp.set_attribute("image_size_y", str(im_height))

    spawn_point = carla.Transform(carla.Location(x=2.5, z=0.8))
    sensor = world.spawn_actor(cam_bp, spawn_point, attach_to=vehicle)
    actor_list.append(sensor)

    sensor.listen(lambda data: process_img(data))


    time.sleep(20)

finally:
    for actor in actor_list:
        actor.destroy()
    print("All cleaned up")
