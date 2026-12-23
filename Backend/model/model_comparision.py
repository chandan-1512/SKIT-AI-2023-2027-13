# import sys
# import os

# # Add the Backend folder so preprocessing.py can be imported
# sys.path.append(
#     os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# )

# from preprocessing import (
#     X_train_processed,
#     X_test_processed,
#     y_train,
#     y_test
# )

# import pandas as pd
# import matplotlib.pyplot as plt

# from sklearn.linear_model import LogisticRegression
# from sklearn.tree import DecisionTreeClassifier
# from sklearn.ensemble import RandomForestClassifier
# from sklearn.model_selection import cross_val_score

# from xgboost import XGBClassifier

# from sklearn.metrics import (
#     accuracy_score,
#     precision_score,
#     recall_score,
#     f1_score,
#     confusion_matrix,
#     ConfusionMatrixDisplay
# )

# # Libraries used for generating the PDF report
# from reportlab.lib.pagesizes import A4
# from reportlab.platypus import (
#     SimpleDocTemplate,
#     Paragraph,
#     Spacer,
#     Table,
#     TableStyle,
#     Image,
#     PageBreak
# )

# from reportlab.lib import colors
# from reportlab.lib.styles import getSampleStyleSheet
# from reportlab.lib.units import inch


# # Get the Backend directory
# BASE_DIR = os.path.dirname(
#     os.path.dirname(os.path.abspath(__file__))
# )

# # Create a folder to store all generated results
# RESULTS_DIR = os.path.join(
#     BASE_DIR,
#     "results"
# )

# os.makedirs(
#     RESULTS_DIR,
#     exist_ok=True
# )


# # Define all the models we want to compare
# models = {

#     "Logistic Regression":
#         LogisticRegression(
#             max_iter=1000,
#             random_state=42
#         ),

#     "Decision Tree":
#         DecisionTreeClassifier(
#             random_state=42
#         ),

#     "Random Forest":
#         RandomForestClassifier(
#             n_estimators=100,
#             random_state=42
#         ),

#     "XGBoost":
#         XGBClassifier(
#             n_estimators=100,
#             random_state=42,
#             eval_metric="logloss"
#         )

# }


# # This list will store the performance of each model
# results = []


# # Train and evaluate every model
# for name, model in models.items():

#     print("\n" + "=" * 50)
#     print(f"Training {name}")
#     print("=" * 50)
#     # 5-Fold Cross Validation
#     cv_scores = cross_val_score(
#     model,
#     X_train_processed,
#     y_train,
#     cv=5,
#     scoring="f1"
# )

#     print(f"5-Fold CV Scores: {cv_scores}")
#     print(f"Average CV F1 Score: {cv_scores.mean():.4f}")


#     # Train the model using the processed training data
#     model.fit(
#         X_train_processed,
#         y_train
#     )

# # Check for Overfitting

# # Training prediction
#     y_train_pred = model.predict(
#     X_train_processed
#     )
#      # Make predictions on the test data
#     y_pred = model.predict(
#         X_test_processed
#     )

# # Training F1 Score
#     train_f1 = f1_score(
#     y_train,
#     y_train_pred
#     )

# # Testing F1 Score
#     test_f1 = f1_score(
#     y_test,
#     y_pred
#     )
   
#     print(f"Train F1 Score: {train_f1:.4f}")
#     print(f"Test F1 Score:  {test_f1:.4f}")
#     print(f"Difference:     {train_f1 - test_f1:.4f}")

#     # Calculate the evaluation metrics
#     accuracy = accuracy_score(
#         y_test,
#         y_pred
#     )

#     precision = precision_score(
#         y_test,
#         y_pred
#     )

#     recall = recall_score(
#         y_test,
#         y_pred
#     )

#     f1 = f1_score(
#         y_test,
#         y_pred
#     )


#     # Generate the confusion matrix
#     cm = confusion_matrix(
#         y_test,
#         y_pred
#     )


#     # Store the results for comparison
#     results.append({

#         "Model": name,

#         "Accuracy": accuracy,

#         "Precision": precision,

#         "Recall": recall,

#         "F1 Score": f1

#     })


#     # Print the model performance in the terminal
#     print(f"Accuracy:  {accuracy:.4f}")
#     print(f"Precision: {precision:.4f}")
#     print(f"Recall:    {recall:.4f}")
#     print(f"F1 Score:  {f1:.4f}")


#     # Create and save the confusion matrix as an image
#     display = ConfusionMatrixDisplay(
#         confusion_matrix=cm
#     )

#     display.plot()

#     plt.title(
#         f"{name} - Confusion Matrix"
#     )


#     # Create a file name based on the model name
#     filename = (
#         name.lower()
#         .replace(" ", "_")
#         + "_cm.png"
#     )


#     cm_path = os.path.join(
#         RESULTS_DIR,
#         filename
#     )


#     plt.savefig(
#         cm_path,
#         bbox_inches="tight",
#         dpi=300
#     )

#     plt.close()


# # Convert all results into a DataFrame
# results_df = pd.DataFrame(
#     results
# )


# # Sort the models according to their F1 score
# results_df = results_df.sort_values(
#     by="F1 Score",
#     ascending=False
# ).reset_index(drop=True)


# # Print the final comparison in the terminal
# print("\n")
# print("=" * 75)
# print("MODEL COMPARISON")
# print("=" * 75)

# print(
#     results_df.to_string(
#         index=False
#     )
# )

# print("=" * 75)


# # The first model after sorting has the highest F1 score
# best_model = results_df.iloc[0]


# # Print the best model details
# print("\nBEST MODEL")

# print(
#     f"Model: {best_model['Model']}"
# )

# print(
#     f"Accuracy: "
#     f"{best_model['Accuracy']:.4f}"
# )

# print(
#     f"F1 Score: "
#     f"{best_model['F1 Score']:.4f}"
# )


# # Save the comparison table as a CSV file
# csv_path = os.path.join(
#     RESULTS_DIR,
#     "model_comparison.csv"
# )

# results_df.to_csv(
#     csv_path,
#     index=False
# )


# # Create an image of the model comparison table
# fig, ax = plt.subplots(
#     figsize=(11, 3)
# )

# ax.axis("off")


# table = ax.table(

#     cellText=results_df.round(4).values,

#     colLabels=results_df.columns,

#     loc="center"

# )


# table.auto_set_font_size(
#     False
# )

# table.set_fontsize(
#     10
# )

# table.scale(
#     1.2,
#     1.7
# )


# plt.title(
#     "Loan Approval Model Comparison",
#     fontsize=15,
#     pad=20
# )


# table_path = os.path.join(
#     RESULTS_DIR,
#     "model_comparison_table.png"
# )


# plt.savefig(
#     table_path,
#     bbox_inches="tight",
#     dpi=300
# )

# plt.close()


# # Create the PDF report
# pdf_path = os.path.join(
#     RESULTS_DIR,
#     "model_evaluation_report.pdf"
# )


# doc = SimpleDocTemplate(

#     pdf_path,

#     pagesize=A4,

#     rightMargin=40,

#     leftMargin=40,

#     topMargin=40,

#     bottomMargin=40

# )


# # This list contains all the elements that will be added to the PDF
# elements = []


# styles = getSampleStyleSheet()


# # Add the report title
# elements.append(

#     Paragraph(

#         "Loan Approval Model Evaluation Report",

#         styles["Title"]

#     )

# )


# elements.append(
#     Spacer(1, 15)
# )


# # Add a short description of the report
# elements.append(

#     Paragraph(

#         "This report presents the performance "
#         "evaluation and comparison of different "
#         "Machine Learning models used for Loan Approval Prediction.",

#         styles["Normal"]

#     )

# )


# elements.append(
#     Spacer(1, 20)
# )


# # Add the best model section
# elements.append(

#     Paragraph(

#         "Best Performing Model",

#         styles["Heading1"]

#     )

# )


# elements.append(
#     Spacer(1, 10)
# )


# # Prepare the data for the best model table
# best_data = [

#     ["Model", best_model["Model"]],

#     ["Accuracy",
#      f"{best_model['Accuracy']:.4f}"],

#     ["Precision",
#      f"{best_model['Precision']:.4f}"],

#     ["Recall",
#      f"{best_model['Recall']:.4f}"],

#     ["F1 Score",
#      f"{best_model['F1 Score']:.4f}"]

# ]


# best_table = Table(

#     best_data,

#     colWidths=[
#         2 * inch,
#         3 * inch
#     ]

# )


# # Apply styling to the best model table
# best_table.setStyle(

#     TableStyle([

#         ("BACKGROUND",
#          (0, 0),
#          (0, -1),
#          colors.lightgrey),

#         ("BACKGROUND",
#          (1, 0),
#          (1, -1),
#          colors.lightgreen),

#         ("GRID",
#          (0, 0),
#          (-1, -1),
#          1,
#          colors.black),

#         ("FONTNAME",
#          (0, 0),
#          (-1, 0),
#          "Helvetica-Bold"),

#         ("ALIGN",
#          (0, 0),
#          (-1, -1),
#          "CENTER"),

#         ("VALIGN",
#          (0, 0),
#          (-1, -1),
#          "MIDDLE"),

#         ("TOPPADDING",
#          (0, 0),
#          (-1, -1),
#          8),

#         ("BOTTOMPADDING",
#          (0, 0),
#          (-1, -1),
#          8)

#     ])

# )


# elements.append(
#     best_table
# )

# elements.append(
#     Spacer(1, 25)
# )


# # Add the model comparison section
# elements.append(

#     Paragraph(

#         "Model Comparison",

#         styles["Heading1"]

#     )

# )


# elements.append(
#     Spacer(1, 10)
# )


# # Prepare data for the comparison table
# comparison_data = []


# # Add the table headings
# comparison_data.append(

#     list(
#         results_df.columns
#     )

# )


# # Add the results of every model
# for _, row in results_df.iterrows():

#     comparison_data.append([

#         row["Model"],

#         f"{row['Accuracy']:.4f}",

#         f"{row['Precision']:.4f}",

#         f"{row['Recall']:.4f}",

#         f"{row['F1 Score']:.4f}"

#     ])


# comparison_table = Table(

#     comparison_data,

#     colWidths=[

#         1.6 * inch,

#         0.9 * inch,

#         0.9 * inch,

#         0.9 * inch,

#         0.9 * inch

#     ]

# )


# # Style the comparison table
# comparison_table.setStyle(

#     TableStyle([

#         ("BACKGROUND",
#          (0, 0),
#          (-1, 0),
#          colors.lightgrey),

#         # Highlight the best model
#         ("BACKGROUND",
#          (0, 1),
#          (-1, 1),
#          colors.lightgreen),

#         ("GRID",
#          (0, 0),
#          (-1, -1),
#          1,
#          colors.black),

#         ("ALIGN",
#          (0, 0),
#          (-1, -1),
#          "CENTER"),

#         ("VALIGN",
#          (0, 0),
#          (-1, -1),
#          "MIDDLE"),

#         ("FONTNAME",
#          (0, 0),
#          (-1, 0),
#          "Helvetica-Bold"),

#         ("FONTNAME",
#          (0, 1),
#          (-1, 1),
#          "Helvetica-Bold"),

#         ("TOPPADDING",
#          (0, 0),
#          (-1, -1),
#          8),

#         ("BOTTOMPADDING",
#          (0, 0),
#          (-1, -1),
#          8)

#     ])

# )


# elements.append(
#     comparison_table
# )


# # Start individual model details on a new page
# elements.append(
#     PageBreak()
# )


# # Add detailed results for every model
# for index, row in results_df.iterrows():

#     model_name = row["Model"]


#     # Add the model name as a heading
#     elements.append(

#         Paragraph(

#             model_name,

#             styles["Heading1"]

#         )

#     )


#     elements.append(
#         Spacer(1, 10)
#     )


#     # Create a table containing the model metrics
#     metrics_data = [

#         ["Metric", "Score"],

#         [
#             "Accuracy",
#             f"{row['Accuracy']:.4f}"
#         ],

#         [
#             "Precision",
#             f"{row['Precision']:.4f}"
#         ],

#         [
#             "Recall",
#             f"{row['Recall']:.4f}"
#         ],

#         [
#             "F1 Score",
#             f"{row['F1 Score']:.4f}"
#         ]

#     ]


#     metrics_table = Table(

#         metrics_data,

#         colWidths=[

#             2.5 * inch,

#             2 * inch

#         ]

#     )


#     # Apply styling to the metrics table
#     metrics_table.setStyle(

#         TableStyle([

#             ("BACKGROUND",
#              (0, 0),
#              (-1, 0),
#              colors.lightgrey),

#             ("GRID",
#              (0, 0),
#              (-1, -1),
#              1,
#              colors.black),

#             ("ALIGN",
#              (0, 0),
#              (-1, -1),
#              "CENTER"),

#             ("FONTNAME",
#              (0, 0),
#              (-1, 0),
#              "Helvetica-Bold"),

#             ("TOPPADDING",
#              (0, 0),
#              (-1, -1),
#              7),

#             ("BOTTOMPADDING",
#              (0, 0),
#              (-1, -1),
#              7)

#         ])

#     )


#     elements.append(
#         metrics_table
#     )


#     elements.append(
#         Spacer(1, 15)
#     )


#     # Add the confusion matrix image
#     elements.append(

#         Paragraph(

#             "Confusion Matrix",

#             styles["Heading2"]

#         )

#     )


#     elements.append(
#         Spacer(1, 10)
#     )


#     # Use the same naming format used while saving the CM
#     filename = (

#         model_name.lower()
#         .replace(" ", "_")
#         + "_cm.png"

#     )


#     cm_path = os.path.join(

#         RESULTS_DIR,

#         filename

#     )


#     # Add the image only if it exists
#     if os.path.exists(cm_path):

#         img = Image(

#             cm_path,

#             width=4.3 * inch,

#             height=4.3 * inch

#         )


#         elements.append(
#             img
#         )


#     # Start the next model on a new page
#     if index < len(results_df) - 1:

#         elements.append(
#             PageBreak()
#         )


# # Generate the final PDF
# doc.build(
#     elements
# )


# # Print the location of generated files
# print("\n" + "=" * 70)

# print("ALL RESULTS GENERATED SUCCESSFULLY!")

# print("=" * 70)

# print(
#     f"\nResults Folder:\n{RESULTS_DIR}"
# )

# print(
#     f"\nPDF Report:\n{pdf_path}"
# )

# print("=" * 70)
import sys
import os

# Add Backend folder to path
sys.path.append(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from preprocessing import (
    X_train_processed,
    X_test_processed,
    y_train,
    y_test
)
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
from sklearn.model_selection import learning_curve
from pathlib import Path
from xgboost import XGBClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    ConfusionMatrixDisplay
)

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch


# Results folder
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

RESULTS_DIR = os.path.join(
    BASE_DIR,
    "results"
)

os.makedirs(RESULTS_DIR, exist_ok=True)


print("=" * 70)
print("70K LOAN DATASET - MODEL COMPARISON")
print("=" * 70)

print("\nTraining data shape:", X_train_processed.shape)
print("Testing data shape:", X_test_processed.shape)


# Define models

models = {

    "Logistic Regression":
        LogisticRegression(
            max_iter=1000,
            random_state=42
        ),

    "Decision Tree":
        DecisionTreeClassifier(
            random_state=42
        ),

    "Random Forest":
        RandomForestClassifier(
            n_estimators=100,
            random_state=42
        ),

    "XGBoost":
        XGBClassifier(
            n_estimators=100,
            random_state=42,
            eval_metric="logloss"
        )
}


results = []


# Generate learning curves for underfitting analysis
def plot_learning_curve(model, model_name, X, y):

    train_sizes, train_scores, validation_scores = learning_curve(
        model,
        X,
        y,
        cv=5,
        scoring="f1",
        train_sizes=np.linspace(0.1, 1.0, 5),
        n_jobs=-1
    )

    train_mean = np.mean(train_scores, axis=1)
    validation_mean = np.mean(validation_scores, axis=1)

    plt.figure(figsize=(8, 5))

    plt.plot(train_sizes, train_mean, marker="o", label="Training F1")
    plt.plot(train_sizes, validation_mean, marker="o", label="Validation F1")

    plt.title(f"Learning Curve - {model_name}")
    plt.xlabel("Training Set Size")
    plt.ylabel("F1 Score")
    plt.legend()
    plt.grid(True)

    output_path = Path(RESULTS_DIR) / f"{model_name.lower().replace(' ', '_')}_learning_curve.png"

    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Learning curve saved: {output_path}")


# Generate learning curves for all models
print("\nGENERATING LEARNING CURVES...")

for name, model in models.items():

    print(f"\nAnalyzing {name}...")

    plot_learning_curve(
        model,
        name,
        X_train_processed,
        y_train
    )

print("\nAll learning curves generated successfully.")


# Train and compare all models
for name, model in models.items():

    print("\n" + "=" * 60)
    print(f"Training {name}")
    print("=" * 60)

    # Cross validation
        # Cross-validation audit
    cv_scores = cross_val_score(
        model,
        X_train_processed,
        y_train,
        cv=5,
        scoring="f1"
    )

    cv_mean = cv_scores.mean()
    cv_std = cv_scores.std()
    cv_min = cv_scores.min()
    cv_max = cv_scores.max()
    cv_range = cv_max - cv_min

    print("\n5-Fold Cross-Validation Audit:")
    print(cv_scores)

    for fold_number, score in enumerate(cv_scores, start=1):
        print(f"Fold {fold_number} F1 Score: {score:.4f}")

    print(f"Mean CV F1: {cv_mean:.4f}")
    print(f"Standard Deviation: {cv_std:.4f}")
    print(f"Minimum CV F1: {cv_min:.4f}")
    print(f"Maximum CV F1: {cv_max:.4f}")
    print(f"CV Range: {cv_range:.4f}")


    # Train model
    model.fit(
        X_train_processed,
        y_train
    )


    # Predictions
    y_train_pred = model.predict(
        X_train_processed
    )

    y_pred = model.predict(
        X_test_processed
    )


    # Calculate metrics
    # train_f1 = f1_score(
    #     y_train,
    #     y_train_pred,
    #     zero_division=0
    # )

    # accuracy = accuracy_score(
    #     y_test,
    #     y_pred
    # )

    # precision = precision_score(
    #     y_test,
    #     y_pred,
    #     zero_division=0
    # )

    # recall = recall_score(
    #     y_test,
    #     y_pred,
    #     zero_division=0
    # )

    # f1 = f1_score(
    #     y_test,
    #     y_pred,
    #     zero_division=0
    # )

    # overfitting_gap = train_f1 - f1


    # print("\nPerformance:")
    # print(f"Accuracy:        {accuracy:.4f}")
    # print(f"Precision:       {precision:.4f}")
    # print(f"Recall:          {recall:.4f}")
    # print(f"F1 Score:        {f1:.4f}")

    # print("\nOverfitting:")
    # print(f"Train F1 Score:  {train_f1:.4f}")
    # print(f"Test F1 Score:   {f1:.4f}")
    # print(f"Difference:      {overfitting_gap:.4f}")


    # # Confusion matrix
    # cm = confusion_matrix(
    #     y_test,
    #     y_pred
    # )

    # print("\nConfusion Matrix:")
    # print(cm)


    # results.append({
    #     "Model": name,
    #     "CV F1": cv_mean,
    #     "Train F1": train_f1,
    #     "Accuracy": accuracy,
    #     "Precision": precision,
    #     "Recall": recall,
    #     "F1 Score": f1,
    #     "Overfitting Gap": overfitting_gap
    # })

    # Calculate training metrics
    train_accuracy = accuracy_score(y_train, y_train_pred)

    train_precision = precision_score(
        y_train, y_train_pred, zero_division=0
    )

    train_recall = recall_score(
        y_train, y_train_pred, zero_division=0
    )

    train_f1 = f1_score(
        y_train, y_train_pred, zero_division=0
    )

    # Calculate testing metrics
    test_accuracy = accuracy_score(y_test, y_pred)

    test_precision = precision_score(
        y_test, y_pred, zero_division=0
    )

    test_recall = recall_score(
        y_test, y_pred, zero_division=0
    )

    test_f1 = f1_score(
        y_test, y_pred, zero_division=0
    )

    # Calculate generalization gaps
    accuracy_gap = train_accuracy - test_accuracy
    precision_gap = train_precision - test_precision
    recall_gap = train_recall - test_recall
    f1_gap = train_f1 - test_f1

    print("\nTRAINING PERFORMANCE")
    print(f"Accuracy:  {train_accuracy:.4f}")
    print(f"Precision: {train_precision:.4f}")
    print(f"Recall:    {train_recall:.4f}")
    print(f"F1 Score:  {train_f1:.4f}")

    print("\nTESTING PERFORMANCE")
    print(f"Accuracy:  {test_accuracy:.4f}")
    print(f"Precision: {test_precision:.4f}")
    print(f"Recall:    {test_recall:.4f}")
    print(f"F1 Score:  {test_f1:.4f}")

    print("\nGENERALIZATION GAPS")
    print(f"Accuracy Gap:  {accuracy_gap:.4f}")
    print(f"Precision Gap: {precision_gap:.4f}")
    print(f"Recall Gap:    {recall_gap:.4f}")
    print(f"F1 Gap:        {f1_gap:.4f}")

    # Store results
    results.append({
        "Model": name,
        "CV F1": cv_mean,

        "Train Accuracy": train_accuracy,
        "Train Precision": train_precision,
        "Train Recall": train_recall,
        "Train F1": train_f1,

        "Test Accuracy": test_accuracy,
        "Test Precision": test_precision,
        "Test Recall": test_recall,
        "Test F1": test_f1,

        "Accuracy Gap": accuracy_gap,
        "Precision Gap": precision_gap,
        "Recall Gap": recall_gap,
        "F1 Gap": f1_gap
    })


    cm = confusion_matrix(
    y_test,
    y_pred
)

    print("\nConfusion Matrix:")
    print(cm)

    display = ConfusionMatrixDisplay(
    confusion_matrix=cm
)

    display.plot()

    plt.title(f"{name} - Confusion Matrix")

    filename = (
        name.lower()
        .replace(" ", "_")
        + "_cm.png"
    )

    cm_path = os.path.join(
        RESULTS_DIR,
        filename
    )

    plt.savefig(
        cm_path,
        bbox_inches="tight",
        dpi=300
    )

    plt.close()


# Create comparison table
results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="Test F1",
    ascending=False
).reset_index(drop=True)


print("\n")
print("=" * 90)
print("FINAL MODEL COMPARISON")
print("=" * 90)

print(
    results_df.to_string(index=False)
)

print("=" * 90)


# Get the model with highest F1
best_model = results_df.iloc[0]

print("\nBEST MODEL BASED ON TEST F1")
print("-" * 40)

# print(f"Model:           {best_model['Model']}")
# print(f"CV F1:           {best_model['CV F1']:.4f}")
# print(f"Train F1:        {best_model['Train F1']:.4f}")
# print(f"Test F1:         {best_model['F1 Score']:.4f}")
# print(f"Accuracy:        {best_model['Accuracy']:.4f}")
# print(f"Overfitting Gap: {best_model['Overfitting Gap']:.4f}")
print(f"Model:           {best_model['Model']}")
print(f"CV F1:           {best_model['CV F1']:.4f}")
print(f"Train F1:        {best_model['Train F1']:.4f}")
print(f"Test F1:         {best_model['Test F1']:.4f}")
print(f"Test Accuracy:   {best_model['Test Accuracy']:.4f}")
print(f"F1 Gap:          {best_model['F1 Gap']:.4f}")


# Save results
csv_path = os.path.join(
    RESULTS_DIR,
    "model_comparison.csv"
)

results_df.to_csv(
    csv_path,
    index=False
)


# Create comparison image
fig, ax = plt.subplots(
    figsize=(13, 4)
)

ax.axis("off")

table = ax.table(
    cellText=results_df.round(4).values,
    colLabels=results_df.columns,
    loc="center"
)

table.auto_set_font_size(False)
table.set_fontsize(9)
table.scale(1.2, 1.8)

plt.title(
    "Loan Approval Model Comparison - 70K Dataset",
    fontsize=15,
    pad=20
)

table_path = os.path.join(
    RESULTS_DIR,
    "model_comparison_table.png"
)

plt.savefig(
    table_path,
    bbox_inches="tight",
    dpi=300
)

plt.close()


# Create PDF report
pdf_path = os.path.join(
    RESULTS_DIR,
    "model_evaluation_report.pdf"
)

doc = SimpleDocTemplate(
    pdf_path,
    pagesize=A4,
    rightMargin=40,
    leftMargin=40,
    topMargin=40,
    bottomMargin=40
)

elements = []

styles = getSampleStyleSheet()


elements.append(
    Paragraph(
        "Loan Approval Model Evaluation Report",
        styles["Title"]
    )
)

elements.append(
    Spacer(1, 15)
)

elements.append(
    Paragraph(
        "This report presents the performance comparison "
        "of four Machine Learning classification models "
        "using the 70K Loan Approval dataset.",
        styles["Normal"]
    )
)

elements.append(
    Spacer(1, 20)
)


# Dataset details
elements.append(
    Paragraph(
        "Dataset Information",
        styles["Heading1"]
    )
)

elements.append(
    Spacer(1, 10)
)

dataset_data = [
    ["Information", "Value"],
    ["Training Samples", str(X_train_processed.shape[0])],
    ["Testing Samples", str(X_test_processed.shape[0])],
    ["Features", str(X_train_processed.shape[1])],
    ["Models Compared", "4"]
]

dataset_table = Table(
    dataset_data,
    colWidths=[
        2.5 * inch,
        2.5 * inch
    ]
)

dataset_table.setStyle(
    TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ])
)

elements.append(dataset_table)
elements.append(Spacer(1, 25))


# Best model details
elements.append(
    Paragraph(
        "Best Performing Model",
        styles["Heading1"]
    )
)

elements.append(Spacer(1, 10))

# best_data = [
#     ["Metric", "Score"],
#     ["Model", best_model["Model"]],
#     ["CV F1", f"{best_model['CV F1']:.4f}"],
#     ["Train F1", f"{best_model['Train F1']:.4f}"],
#     ["Accuracy", f"{best_model['Accuracy']:.4f}"],
#     ["Precision", f"{best_model['Precision']:.4f}"],
#     ["Recall", f"{best_model['Recall']:.4f}"],
#     ["Test F1", f"{best_model['F1 Score']:.4f}"],
#     ["Overfitting Gap", f"{best_model['Overfitting Gap']:.4f}"]
# ]
best_data = [
    ["Metric", "Score"],
    ["Model", best_model["Model"]],
    ["CV F1", f"{best_model['CV F1']:.4f}"],

    ["Train Accuracy", f"{best_model['Train Accuracy']:.4f}"],
    ["Train Precision", f"{best_model['Train Precision']:.4f}"],
    ["Train Recall", f"{best_model['Train Recall']:.4f}"],
    ["Train F1", f"{best_model['Train F1']:.4f}"],

    ["Test Accuracy", f"{best_model['Test Accuracy']:.4f}"],
    ["Test Precision", f"{best_model['Test Precision']:.4f}"],
    ["Test Recall", f"{best_model['Test Recall']:.4f}"],
    ["Test F1", f"{best_model['Test F1']:.4f}"],

    ["Accuracy Gap", f"{best_model['Accuracy Gap']:.4f}"],
    ["Precision Gap", f"{best_model['Precision Gap']:.4f}"],
    ["Recall Gap", f"{best_model['Recall Gap']:.4f}"],
    ["F1 Gap", f"{best_model['F1 Gap']:.4f}"]
]

best_table = Table(
    best_data,
    colWidths=[
        2.5 * inch,
        2.5 * inch
    ]
)

best_table.setStyle(
    TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ])
)

elements.append(best_table)
elements.append(Spacer(1, 25))


# Model comparison
elements.append(
    Paragraph(
        "Model Comparison",
        styles["Heading1"]
    )
)

elements.append(Spacer(1, 10))

# comparison_data = [
#     list(results_df.columns)
# ]

# for _, row in results_df.iterrows():

#     comparison_data.append([
#         row["Model"],
#         f"{row['CV F1']:.4f}",
#         f"{row['Train F1']:.4f}",
#         f"{row['Accuracy']:.4f}",
#         f"{row['Precision']:.4f}",
#         f"{row['Recall']:.4f}",
#         f"{row['F1 Score']:.4f}",
#         f"{row['Overfitting Gap']:.4f}"
#     ])
comparison_data = [
    list(results_df.columns)
]

for _, row in results_df.iterrows():
    comparison_data.append([
        row["Model"]
    ] + [
        f"{row[column]:.4f}"
        for column in results_df.columns[1:]
    ])


# comparison_table = Table(
#     comparison_data,
#     colWidths=[
#         1.2 * inch,
#         0.7 * inch,
#         0.7 * inch,
#         0.7 * inch,
#         0.7 * inch,
#         0.7 * inch,
#         0.7 * inch,
#         0.9 * inch
#     ]
# )
comparison_table = Table(
    comparison_data,
    colWidths=[
        1.05 * inch
    ] + [
        0.46 * inch
    ] * (len(results_df.columns) - 1)
)

comparison_table.setStyle(
    TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
    ])
)

elements.append(comparison_table)
elements.append(PageBreak())


# Add individual model details
for index, row in results_df.iterrows():

    model_name = row["Model"]

    elements.append(
        Paragraph(
            model_name,
            styles["Heading1"]
        )
    )

    elements.append(Spacer(1, 10))

    # metrics_data = [
    #     ["Metric", "Score"],
    #     ["CV F1", f"{row['CV F1']:.4f}"],
    #     ["Train F1", f"{row['Train F1']:.4f}"],
    #     ["Accuracy", f"{row['Accuracy']:.4f}"],
    #     ["Precision", f"{row['Precision']:.4f}"],
    #     ["Recall", f"{row['Recall']:.4f}"],
    #     ["Test F1", f"{row['F1 Score']:.4f}"],
    #     ["Overfitting Gap", f"{row['Overfitting Gap']:.4f}"]
    # ]
    metrics_data = [
    ["Metric", "Score"],
    ["CV F1", f"{row['CV F1']:.4f}"],

    ["Train Accuracy", f"{row['Train Accuracy']:.4f}"],
    ["Train Precision", f"{row['Train Precision']:.4f}"],
    ["Train Recall", f"{row['Train Recall']:.4f}"],
    ["Train F1", f"{row['Train F1']:.4f}"],

    ["Test Accuracy", f"{row['Test Accuracy']:.4f}"],
    ["Test Precision", f"{row['Test Precision']:.4f}"],
    ["Test Recall", f"{row['Test Recall']:.4f}"],
    ["Test F1", f"{row['Test F1']:.4f}"],

    ["Accuracy Gap", f"{row['Accuracy Gap']:.4f}"],
    ["Precision Gap", f"{row['Precision Gap']:.4f}"],
    ["Recall Gap", f"{row['Recall Gap']:.4f}"],
    ["F1 Gap", f"{row['F1 Gap']:.4f}"]
]
    metrics_table = Table(
        metrics_data,
        colWidths=[
            2.5 * inch,
            2 * inch
        ]
    )

    metrics_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
        ])
    )

    elements.append(metrics_table)
    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph(
            "Confusion Matrix",
            styles["Heading2"]
        )
    )

    elements.append(Spacer(1, 10))

    filename = (
        model_name.lower()
        .replace(" ", "_")
        + "_cm.png"
    )

    cm_path = os.path.join(
        RESULTS_DIR,
        filename
    )

    if os.path.exists(cm_path):

        img = Image(
            cm_path,
            width=4.3 * inch,
            height=4.3 * inch
        )

        elements.append(img)

    if index < len(results_df) - 1:
        elements.append(PageBreak())


# Generate PDF
doc.build(elements)


print("\n" + "=" * 70)
print("ALL RESULTS GENERATED SUCCESSFULLY!")
print("=" * 70)

print(f"\nComparison CSV:\n{csv_path}")
print(f"\nComparison Table:\n{table_path}")
print(f"\nPDF Report:\n{pdf_path}")

print("=" * 70)