import glob
from stable_baselines3 import PPO
import os
import sys
import time as t
import random
from carEnv import CarEnv
import torch as th


models_dir = f"models/{int(t.time())}"
logs_dir = f"logs/{int(t.time())}"


if not os.path.exists(models_dir):
	os.makedirs(models_dir)

if not os.path.exists(logs_dir):
	os.makedirs(logs_dir)
	
env = CarEnv()
env.reset()
model = PPO("MlpPolicy", env, verbose = 1, learning_rate= 0.001, tensorboard_log=logs_dir)

iters = 0
while iters < 3:
	iters += 1
	model.learn()




