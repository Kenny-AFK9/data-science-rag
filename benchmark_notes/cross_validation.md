# Cross-Validation

## K-Fold Procedure

K-fold cross-validation divides the data into K folds. In each iteration, the model trains on K minus one folds and validates on the remaining fold. Each fold serves as validation once.

## Evaluation

The mean score across folds summarizes model performance. Variability across fold scores indicates how sensitive performance is to different data splits.