import tensorflow as tf
import pandas as pd
import numpy as np
from neuralnetwork import FootballPredictionModel

model = FootballPredictionModel()

test_samples = pd.DataFrame(
    {
        "name": ["Rashford", "Kane", "Salah", "Firmino", "Sterling","Ronaldo"],
        "team": [13,13,11,11,11,13],
    }
)
