import carla
import stable_baselines3
import random
import gymnasium as gym
from gymnasium import spaces
import numpy as np
import time as t


client = carla.Client('localhost', 2000)
world = client.get_world()

env = gym.make()

vehicle_blueprints = world.get_blueprint_library().filter('*vehicle*')
spawn_points = world.get_map().get_spawn_points()


ego_vehicle = world.spawn_actor(random.choice(vehicle_blueprints), random.choice(spawn_points))
# Create a transform to place the camera on top of the vehicle
camera_init_trans = carla.Transform(carla.Location(z=1.5))

# We create the camera through a blueprint that defines its properties
camera_bp = world.get_blueprint_library().find('sensor.camera.rgb')

# We spawn the camera and attach it to our ego vehicle
camera = world.spawn_actor(camera_bp, camera_init_trans, attach_to=ego_vehicle)

ego_vehicle.set_autopilot(True)

t.sleep(2000)
world.reset()
ego_vehicle.reset()

nChannels = 3
height = 240
width = 320

deltaSec = 0.2

class CarlaEnv(gym.env):

    idealSpeed = 40
    im_width = width
    im_height = height

    def __init__(self):

        self.action_space = spaces.MultiDiscrete([9])

        self.observation_space = spaces.Dict({
            'image': spaces.Box(low=0.0, high=1.0,shape=(height, width, nChannels), dtype=np.float32),
            'float_input': spaces.Box(low=-1.0, high=1.0, shape=(1,), dtype=np.float32)
        })

        self.client = carla.Client("localhost", 2000)
        self.client.set_timeout(4.0)
        self.world = self.client.get_world()

        self.settings = self.world.get_settings()
        self.settings.no_rendering_mode = True
        self.settings.synchronous_mode = False
        self.settings.fixed_delta_seconds = deltaSec
        self.world.apply_settings(self.settings)
        self.blueprint_library = self.world.get_blueprint_library()
        self.model_3 = self.blueprint_library.filter("model3")[0]
        self.route = None
	
