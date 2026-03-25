import os
import pickle

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split


DATA_PATH = os.path.join(os.path.dirname(__file__), "data.pickle")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.p")


if not os.path.exists(DATA_PATH):
	raise FileNotFoundError(f"Dataset file '{DATA_PATH}' not found.")

with open(DATA_PATH, "rb") as file_obj:
	data_dict = pickle.load(file_obj)

data = np.asarray(data_dict["data"])
labels = np.asarray(data_dict["labels"])

if len(data) == 0 or len(labels) == 0:
	raise ValueError("Dataset is empty. Collect data and create data.pickle before training.")

x_train, x_test, y_train, y_test = train_test_split(
	data,
	labels,
	test_size=0.2,
	shuffle=True,
	stratify=labels,
	random_state=42,
)

model = RandomForestClassifier(random_state=42)
model.fit(x_train, y_train)

y_predict = model.predict(x_test)
score = accuracy_score(y_predict, y_test)

print("{}% of samples were classified correctly !".format(score * 100))

with open(MODEL_PATH, "wb") as file_obj:
	pickle.dump({"model": model}, file_obj)