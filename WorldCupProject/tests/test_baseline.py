import pandas as pd
from baseline_linear import preprocess, train_linear


def test_train_linear_basic():
    df = pd.DataFrame({
        'goles_equipo_a': [1,2,3,4,5,0],
        'goles_equipo_b': [0,1,1,2,3,0],
        'equipo_a': ['A','A','B','B','C','C'],
        'equipo_b': ['X','X','Y','Y','Z','Z'],
        'fecha_partido': ['01-01-2020']*6,
        'fase': ['Fecha 1']*6
    })
    df2 = preprocess(df)
    features = ['goles_equipo_a','fase_num','avg_goles_a','avg_goles_b']
    X = df2[features].fillna(0)
    y = df2['goles_equipo_b']
    model, results = train_linear(X, y, test_size=0.5, random_state=1)
    assert 'metrics' in results
    assert 'MSE' in results['metrics']
    assert results['metrics']['R2'] <= 1.0
