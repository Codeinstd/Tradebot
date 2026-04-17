# models/model.py
from turtle import st
import streamlit as st
from sklearn.ensemble import RandomForestClassifier
import pandas as pd

from models.xgb_model import train_xgb_model

def train_model(df):
    """
    Train a RandomForest model for trading signals.
    
    Args:
        df: DataFrame with indicators
        
    Returns:
        Trained RandomForest model
    """
    # Prepare features
    features = ['returns', 'ma_10', 'ma_50', 'rsi']
    X = df[features].dropna()
    
    # Create target: 1 if close price rises, 0 otherwise
    y = (df['close'].shift(-1) > df['close']).astype(int)
    y = y[:len(X)]
    
    # Train model
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    
    return model

@st.cache_resource
def get_model(df):
    return train_xgb_model(df)