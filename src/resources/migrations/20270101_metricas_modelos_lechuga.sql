-- Metricas y descripcion de los modelos de lechuga instalados desde el 27/12/2026
-- (los mismos valores que ya trae yaku_data.sql).
BEGIN;

UPDATE modelos_ml
SET descripcion = 'Modelo predictivo RandomForest para cultivo de Lechugas. Etiquetas generadas con la regla equilibrada 2 de 4 (no son riegos reales) y temperatura de suelo simulada.',
    precision_modelo = 99.67, precision_score = 0.9976, recall_score = 0.9976, f1_score = 0.9976,
    version = '1.0.2', fecha_entrenamiento = '2026-12-27 17:54:00'
WHERE id = 2 AND ruta_archivo = 'modelo_riego_lettuce_rf.joblib';

UPDATE modelos_ml
SET descripcion = 'Modelo predictivo XGBoost para cultivo de Lechugas. Etiquetas generadas con la regla equilibrada 2 de 4 (no son riegos reales) y temperatura de suelo simulada.',
    precision_modelo = 99.83, precision_score = 0.9976, recall_score = 1.0000, f1_score = 0.9988,
    version = '1.0.2', fecha_entrenamiento = '2026-12-27 17:54:00'
WHERE id = 7 AND ruta_archivo = 'modelo_riego_lettuce_xgb.joblib';

COMMIT;
