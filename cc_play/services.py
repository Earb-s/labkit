from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

FEATURE_COLUMNS = [
    'CC_Quartz',
    'CC_Hematite',
    'CC_Magnetite',
    'CC_Microcline',
    'CC_Anorthite',
    'CC_Anorthoclase',
    'CC_Muscovite',
    'CC_Amorphous',
    'Percent_CK',
    'VMD',
]

DROP_COLUMNS = [
    'BET', 'CC_LOI', 'Raw_Calcite', 'Raw_Albite', 'RUN', 'CC_Goethite',
    'Raw_SiO2 (%)', 'Raw_Al2O3 (%)', 'Raw_Fe2O3 (%)', 'Raw_CaO (%)', 'Raw_MgO (%)',
    'Raw_SO3 (%)', 'Raw_Na2O (%)', 'Raw_K2O (%)', 'Raw_TiO2 (%)', 'Raw_Cr2O3 (%)',
    'Raw_P2O5 (%)', 'Raw_MnO (%)', 'Raw_SrO (%)', 'Raw_ZnO (%)', 'Raw_ZrO (%)',
    'Raw_Cl (%)', 'Raw_CuO (%)', 'Raw_NiO (%)', 'Raw_Rb2O (%)', 'Raw_CoO (%)',
    'Raw_V2O5 (%)', 'Raw_As2O3 (%)', 'Raw_Y2O3 (%)', 'CC_SiO2 (%)', 'CC_Al2O3 (%)',
    'CC_Fe2O3 (%)', 'CC_CaO (%)', 'CC_MgO (%)', 'CC_SO3 (%)', 'CC_Na2O (%)',
    'CC_K2O (%)', 'CC_TiO2 (%)', 'CC_Cr2O3 (%)', 'CC_P2O5 (%)', 'CC_MnO (%)',
    'CC_SrO (%)', 'CC_ZnO (%)', 'CC_ZrO2 (%)', 'CC_Cl (%)', 'CC_CuO (%)',
    'CC_NiO (%)', 'CC_CoO (%)', 'CC_Rb2O (%)', 'CC_Y2O3 (%)', 'CC_BaO (%)',
    'CC_V2O5 (%)', 'CC_As2O3 (%)',
]

TARGETS = {
    'strength_28d': {'column': '28DS', 'label': '28 Day Strength', 'unit': 'ksc'},
    'strength_1d': {'column': '1DS', 'label': '1 Day Strength', 'unit': 'ksc'},
    'water_binder': {'column': 'w/b', 'label': 'Water / Binder', 'unit': ''},
}

DATASET_PATH = Path(__file__).resolve().parents[1] / 'CC_play-main' / 'CC.csv'


def _load_training_frame() -> pd.DataFrame:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f'Dataset not found: {DATASET_PATH}')

    df = pd.read_csv(DATASET_PATH)
    df = df.drop(columns=DROP_COLUMNS, errors='ignore')
    missing = [col for col in FEATURE_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f'Missing required feature columns: {missing}')
    return df


@lru_cache(maxsize=1)
def train_models() -> tuple[dict, pd.DataFrame, dict]:
    df = _load_training_frame()
    x_all = df[FEATURE_COLUMNS].apply(pd.to_numeric, errors='coerce')

    models: dict[str, RandomForestRegressor] = {}
    metrics: dict[str, float] = {}

    for key, target in TARGETS.items():
        y_all = pd.to_numeric(df[target['column']], errors='coerce')
        valid_rows = x_all.notna().all(axis=1) & y_all.notna()
        x = x_all.loc[valid_rows]
        y = y_all.loc[valid_rows]

        model = RandomForestRegressor(n_estimators=150, random_state=0)
        model.fit(x, y)

        preds = model.predict(x)
        models[key] = model
        metrics[key] = float(mean_absolute_error(y, preds))

    return models, x_all, metrics


def _to_feature_frame(inputs: dict[str, float]) -> pd.DataFrame:
    return pd.DataFrame(
        {
            'CC_Quartz': [inputs['cc_quartz']],
            'CC_Hematite': [inputs['cc_hematite']],
            'CC_Magnetite': [inputs['cc_magnetite']],
            'CC_Microcline': [inputs['cc_microcline']],
            'CC_Anorthite': [inputs['cc_anorthite']],
            'CC_Anorthoclase': [inputs['cc_anorthoclase']],
            'CC_Muscovite': [inputs['cc_muscovite']],
            'CC_Amorphous': [inputs['cc_amorphous']],
            'Percent_CK': [inputs['percent_ck']],
            'VMD': [inputs['vmd']],
        }
    )


def _surface_figure_28d(model: RandomForestRegressor, inputs: dict[str, float]) -> go.Figure:
    percent_ck, muscovite = np.meshgrid(np.linspace(13, 70, 24), np.linspace(0, 20, 24))

    surface_frame = pd.DataFrame(
        {
            'CC_Quartz': np.full(percent_ck.size, inputs['cc_quartz']),
            'CC_Hematite': np.full(percent_ck.size, inputs['cc_hematite']),
            'CC_Magnetite': np.full(percent_ck.size, inputs['cc_magnetite']),
            'CC_Microcline': np.full(percent_ck.size, inputs['cc_microcline']),
            'CC_Anorthite': np.full(percent_ck.size, inputs['cc_anorthite']),
            'CC_Anorthoclase': np.full(percent_ck.size, inputs['cc_anorthoclase']),
            'CC_Muscovite': muscovite.reshape(-1),
            'CC_Amorphous': np.full(percent_ck.size, inputs['cc_amorphous']),
            'Percent_CK': percent_ck.reshape(-1),
            'VMD': np.full(percent_ck.size, inputs['vmd']),
        }
    )

    z_values = model.predict(surface_frame).reshape(percent_ck.shape)

    fig = go.Figure(data=[go.Surface(x=muscovite, y=percent_ck, z=z_values, colorscale='Turbo', showscale=False)])
    fig.update_traces(contours_z=dict(show=True, usecolormap=True, highlightcolor='#f4a261', project_z=True))
    fig.update_layout(
        scene=dict(
            xaxis_title='CC Muscovite',
            yaxis_title='Percent CK',
            zaxis_title='28D Strength',
            bgcolor='rgba(0,0,0,0)',
        ),
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor='rgba(0,0,0,0)',
        height=360,
    )
    return fig


def _surface_figure_1d(model: RandomForestRegressor, inputs: dict[str, float]) -> go.Figure:
    vmd, anorthite = np.meshgrid(np.linspace(5, 20, 24), np.linspace(0, 13, 24))

    surface_frame = pd.DataFrame(
        {
            'CC_Quartz': np.full(vmd.size, inputs['cc_quartz']),
            'CC_Hematite': np.full(vmd.size, inputs['cc_hematite']),
            'CC_Magnetite': np.full(vmd.size, inputs['cc_magnetite']),
            'CC_Microcline': np.full(vmd.size, inputs['cc_microcline']),
            'CC_Anorthite': anorthite.reshape(-1),
            'CC_Anorthoclase': np.full(vmd.size, inputs['cc_anorthoclase']),
            'CC_Muscovite': np.full(vmd.size, inputs['cc_muscovite']),
            'CC_Amorphous': np.full(vmd.size, inputs['cc_amorphous']),
            'Percent_CK': np.full(vmd.size, inputs['percent_ck']),
            'VMD': vmd.reshape(-1),
        }
    )

    z_values = model.predict(surface_frame).reshape(vmd.shape)

    fig = go.Figure(data=[go.Surface(x=vmd, y=anorthite, z=z_values, colorscale='Cividis', showscale=False)])
    fig.update_traces(contours_z=dict(show=True, usecolormap=True, highlightcolor='#2a9d8f', project_z=True))
    fig.update_layout(
        scene=dict(
            xaxis_title='VMD',
            yaxis_title='CC Anorthite',
            zaxis_title='1D Strength',
            bgcolor='rgba(0,0,0,0)',
        ),
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor='rgba(0,0,0,0)',
        height=360,
    )
    return fig


def build_dashboard(inputs: dict[str, float]) -> dict:
    models, _x_all, metrics = train_models()
    input_frame = _to_feature_frame(inputs)

    predictions = {
        key: float(models[key].predict(input_frame)[0])
        for key in TARGETS
    }

    fig_28d = _surface_figure_28d(models['strength_28d'], inputs)
    fig_1d = _surface_figure_1d(models['strength_1d'], inputs)

    input_table = [
        {'name': col, 'value': float(input_frame.iloc[0][col])}
        for col in FEATURE_COLUMNS
    ]

    return {
        'predictions': predictions,
        'metrics': metrics,
        'input_table': input_table,
        'plot_28d_html': fig_28d.to_html(full_html=False, include_plotlyjs=False, config={'responsive': True}),
        'plot_1d_html': fig_1d.to_html(full_html=False, include_plotlyjs=False, config={'responsive': True}),
    }
