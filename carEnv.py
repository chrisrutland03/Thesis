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


show_preview = False
im_width = 640
im_height = 480

class CarEnv:
    show_cam = False
    im_width = im_width
    im_height = im_height
    

    def __init__(self):
        self.client = carla.Client("localhost", 2000)
        self.client.set_timeout(3.0)
        self.world = self.client.get_world()
        self.blueprint_library = self.world.get_blueprint_library()
        self.model_3  = self.blueprint_library.filter("model3")[0]

    def reset(self):
        self.collision_hist = []
        self.actor_list = []

        self.transform = random.choice(self.world.get_map().get_spawn_points())
        self.vehicle = self.world.spawn_actor(self.model_3, self.transform)
        self.actor_list.append(self.vehicle)

        self.rgb_cam = self.blueprint_library.find("sensor.camera.rgb")
        self.rgb_cam.set_attribute("image_size_x",  str(self.im_width))
        self.rgb_cam.set_attribute("image_size_y",  str(self.im_height))

        transform = carla.Transform(carla.location(x = 2.5, z = 0.7))
        self.sensor = self.world.spawn_actor(self.rgb_cam, transform,  attach_to=self.vehicle)
        self.actor_list.append(self.sensor)
        self.sensor.listen(lambda data: self.process_img(data))

        self.vehicle.apply_control(carla.VehicleControl(throttle = 0.0, brake = 0.0))
        time.sleep(4)

        collision_sensor = self.blueprint_library.find("sensor.other.collision")
        self.collision_sensor = self.world.spawn_actor(collision_sensor, transform, attach_to = self.vehicle)
        self.actor_list.appen(collision_sensor)
        collision_sensor.listen(lambda event: self.collision_data(event))



    def process_img(self, image):
        i = np.array(image.raw_data)
        i2 = i.reshape(im_height, im_width, 4)
        i3 = i2[:, :, :3]
        cv2.imshow("", i3)
        cv2.waitKey(1)
        return i3/255.0

    def collision_data(self):
        
        

    def step(self, action):
        return obs, reward, done, extra_info