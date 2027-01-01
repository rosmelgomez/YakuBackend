-- Metricas y descripcion de los modelos de tomate instalados (etiquetas por reglas).
BEGIN;

UPDATE modelos_ml
SET descripcion = 'Modelo predictivo RandomForest para cultivo de Tomates. Etiquetas generadas con reglas (suelo seco y demanda climática; no son riegos reales) sobre un dataset público, con temperatura de suelo derivada de la ambiente.',
    precision_modelo = 97.33, precision_score = 0.9344, recall_score = 1.0000, f1_score = 0.9661,
    version = '1.0.2', fecha_entrenamiento = '2026-10-10 15:36:00'
WHERE id = 1 AND ruta_archivo = 'modelo_riego_tomato_rf.joblib';

UPDATE modelos_ml
SET descripcion = 'Modelo predictivo XGBoost para cultivo de Tomates. Etiquetas generadas con reglas (suelo seco y demanda climática; no son riegos reales) sobre un dataset público, con temperatura de suelo derivada de la ambiente.',
    precision_modelo = 97.00, precision_score = 0.9303, recall_score = 0.9956, f1_score = 0.9619,
    version = '1.0.2', fecha_entrenamiento = '2026-10-10 15:36:00'
WHERE id = 6 AND ruta_archivo = 'modelo_riego_tomato_xgb.joblib';

COMMIT;
