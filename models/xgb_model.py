# models/xgb_model.py
import streamlit as st
from xgboost import XGBClassifier

@st.cache_resource
def train_xgb_model(df):
    return train_xgb_model(df)

    df['target'] = (df['close'].shift(-1) > df['close']).astype(int)
    df = df.dropna()

    features = [
        'returns','ma_10','ma_50','rsi',
        'volatility','momentum','volume_spike'
    ]

    X = df[features]
    y = df['target']

    model = XGBClassifier(
        n_estimators=200,   # reduced for speed
        max_depth=5,
        learning_rate=0.1,
        n_jobs=-1           # use all CPU cores 🔥
    )

    model.fit(X, y)

    return model, features
    
    




