# File: src/agents/model_agent.py
# Updated ModelAgent to register to bus and accept messages (trigger training from EDA if desired)
import os
import pickle
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split, RandomizedSearchCV, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer

from tools.file_tools import FileTools
from tools.memory_tools import MemoryTools
from tools.model_tools import ModelTools

try:
    from core.a2a_bus import A2ABus
except Exception:
    A2ABus = None

class ModelAgent:
    def __init__(self, a2a_bus: A2ABus = None, output_dir="models", random_state=42, n_iter_search=20, cv=3):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.file_tool = FileTools()
        self.memory = MemoryTools()
        self.model_tool = ModelTools(output_dir=self.output_dir)
        self.random_state = random_state
        self.n_iter_search = n_iter_search
        self.cv = cv
        self.a2a_bus = a2a_bus
        if self.a2a_bus and hasattr(self.a2a_bus, "register_agent"):
            self.a2a_bus.register_agent("model")

    def poll_messages_and_run(self, df: pd.DataFrame):
        """
        Check for A2A messages sent to the model agent
        and auto-run training if EDA is completed.
        """
        if not self.a2a_bus:
            return None

        messages = self.a2a_bus.fetch("model", consume=True)
        trained_result = None

        for msg in messages:
            if msg.get("topic") == "eda.completed":
                payload = msg.get("payload", {})
                self.memory.save("eda_output", payload)
                num_cols = payload.get("numeric_columns", [])
                target = num_cols[-1] if num_cols else df.columns[-1]
                trained_result = self.run(df, target_col=target)

        return trained_result

    def run(self, df: pd.DataFrame, target_col: str = None, test_size=0.2, random_state=None):
        try:
            if not target_col:
                target_col = df.columns[-1]

            result = self.model_tool.train(df, target_col)
            if result.get("status") != "success":
                return result

            # Save result to memory
            self.memory.save("model_output", result)

            # publish to verifier
            if self.a2a_bus:
                self.a2a_bus.publish(
                    from_agent="model",
                    to="verifier",
                    topic="model.trained",
                    payload={"model_output": result}
                )

            return result

        except Exception as e:
            return {"status": "error", "error": str(e)}
