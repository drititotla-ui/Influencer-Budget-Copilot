"""Data preparation, Random Forest training, predictions and ranking."""
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
MODEL_PATH = ROOT / 'trained_model.joblib'
NUMERIC = ['followers','engagement_rate','average_views','promotion_cost']
CATEGORICAL = ['platform','category']
FEATURES = NUMERIC + CATEGORICAL
TARGETS = ['actual_views','actual_engagements']

def prepare_data(df, historical=False):
    df = df.copy()
    required = ['influencer_id','influencer_name'] + FEATURES + (['campaign_id']+TARGETS if historical else [])
    missing = set(required)-set(df.columns)
    if missing:
        raise ValueError(f'Missing columns: {sorted(missing)}')
    for col in ['influencer_id','influencer_name']+CATEGORICAL+(['campaign_id'] if historical else []):
        df[col] = df[col].astype('string').str.strip().replace('',pd.NA)
    for col in NUMERIC+(TARGETS if historical else []):
        df[col] = pd.to_numeric(df[col], errors='coerce').replace([np.inf,-np.inf],np.nan)
    df = df.dropna(subset=required)
    valid = (df['followers']>0)&(df['average_views']>=0)&(df['promotion_cost']>0)&df['engagement_rate'].between(0,100)
    if historical:
        valid &= (df[TARGETS]>=0).all(axis=1)
    df = df.loc[valid].drop_duplicates(subset=['campaign_id' if historical else 'influencer_id']).reset_index(drop=True)
    if df.empty:
        raise ValueError('No valid records after cleaning.')
    return df

def load_data(path=DATA/'influencers.csv'):
    return prepare_data(pd.read_csv(path))

def _pipeline():
    preprocess = ColumnTransformer([('numeric','passthrough',NUMERIC),('categorical',OneHotEncoder(handle_unknown='ignore'),CATEGORICAL)])
    return Pipeline([('preprocess',preprocess),('regressor',RandomForestRegressor(n_estimators=120,min_samples_leaf=3,random_state=42,n_jobs=1))])

def train_model(history_path=DATA/'historical_campaigns.csv', model_path=MODEL_PATH):
    history = prepare_data(pd.read_csv(history_path),historical=True)
    train_idx,test_idx = next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(history,groups=history['influencer_id']))
    train,test = history.iloc[train_idx],history.iloc[test_idx]
    models,metrics = {},{}
    for target in TARGETS:
        model = _pipeline().fit(train[FEATURES], train[target])
        pred = model.predict(test[FEATURES])
        metrics[target] = {'MAE':float(mean_absolute_error(test[target],pred)), 'RMSE':float(np.sqrt(mean_squared_error(test[target],pred))), 'R2':float(r2_score(test[target],pred))}
        models[target] = _pipeline().fit(history[FEATURES],history[target])
    bundle = {'models':models,'metrics':metrics,'train_rows':len(train),'test_rows':len(test)}
    joblib.dump(bundle,model_path)
    return bundle

def load_model():
    # Only load a locally generated, trusted model file.
    return joblib.load(MODEL_PATH) if MODEL_PATH.exists() else train_model()

def predict_performance(influencers=None, bundle=None):
    df = load_data() if influencers is None else prepare_data(influencers)
    bundle = load_model() if bundle is None else bundle
    df['predicted_views'] = np.maximum(0,np.rint(bundle['models']['actual_views'].predict(df[FEATURES]))).astype(int)
    df['predicted_engagements'] = np.maximum(0,np.rint(bundle['models']['actual_engagements'].predict(df[FEATURES]))).astype(int)
    return df

def rank_influencers(predictions=None, target_categories=None, view_weight=.05):
    df = predict_performance() if predictions is None else predictions.copy()
    if target_categories:
        if isinstance(target_categories,str): target_categories = [target_categories]
        categories = {c.strip().casefold() for c in target_categories}
        df = df[df['category'].str.casefold().isin(categories)].copy()
    # Engagement-equivalent utility, not sales or monetary ROI.
    df['utility'] = df['predicted_engagements'] + view_weight*df['predicted_views']
    df['ranking_score'] = 1000*df['utility']/df['promotion_cost']
    df['cost_per_engagement'] = df['promotion_cost']/df['predicted_engagements'].replace(0,np.nan)
    df['cost_per_1000_views'] = 1000*df['promotion_cost']/df['predicted_views'].replace(0,np.nan)
    return df.sort_values(['ranking_score','influencer_id'],ascending=[False,True]).reset_index(drop=True)

if __name__ == '__main__':
    raw_profiles = pd.read_csv(DATA / 'influencers.csv')
    raw_history = pd.read_csv(DATA / 'historical_campaigns.csv')
    profiles = prepare_data(raw_profiles)
    history = prepare_data(raw_history, historical=True)
    print(f"Influencers after cleaning: {len(profiles)} / {len(raw_profiles)}")
    print(f"Campaigns after cleaning: {len(history)} / {len(raw_history)}")
    bundle = train_model()
    print(f"Training rows: {bundle['train_rows']}")
    print(f"Testing rows: {bundle['test_rows']}")
    print("\nHeld-out model metrics (synthetic data):")
    for target, metrics in bundle['metrics'].items():
        print(f"{target}: R2={metrics['R2']:.4f}, MAE={metrics['MAE']:.2f}, RMSE={metrics['RMSE']:.2f}")
    predictions = predict_performance(profiles, bundle)
    print("\nExample predictions:")
    print(predictions[['influencer_id', 'category', 'predicted_views', 'predicted_engagements']].head().to_string(index=False))
    print(f"\nSaved model: {MODEL_PATH}")
