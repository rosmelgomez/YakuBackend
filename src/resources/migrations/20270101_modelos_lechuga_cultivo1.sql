-- Modelos de lechuga entrenados con el cultivo 1 del segundo dataset.
BEGIN;

UPDATE modelos_ml
SET descripcion = 'Modelo predictivo RandomForest para cultivo de Lechugas. Entrenado con 1305 registros de un segundo dataset; métricas: media de 30 particiones. Sin validar en campo: puede recomendar regar suelo húmedo y no regar suelo seco.',
    precision_modelo = 98.89, precision_score = 0.9546, recall_score = 0.9506, f1_score = 0.9516,
    version = '2.0.0', fecha_entrenamiento = '2027-01-01 18:42:00'
WHERE id = 2 AND ruta_archivo = 'modelo_riego_lettuce_rf.joblib';

UPDATE modelos_ml
SET descripcion = 'Modelo predictivo XGBoost para cultivo de Lechugas. Entrenado con 1305 registros de un segundo dataset; métricas: media de 30 particiones. Sin validar en campo: puede recomendar regar suelo húmedo y no regar suelo seco.',
    precision_modelo = 99.13, precision_score = 0.9837, recall_score = 0.9454, f1_score = 0.9633,
    version = '2.0.0', fecha_entrenamiento = '2027-01-01 18:42:00'
WHERE id = 7 AND ruta_archivo = 'modelo_riego_lettuce_xgb.joblib';

COMMIT;
