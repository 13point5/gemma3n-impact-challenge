import pandas as pd
import json
import os
import logging
from typing import List, Dict

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)


def read_results_csv(csv_path: str) -> pd.DataFrame:
    """Read and parse the results.csv file properly handling multiline HTML."""
    logging.info(f"Reading results from {csv_path}")

    # Read the CSV with proper handling of multiline content
    try:
        df = pd.read_csv(csv_path, dtype=str)
        logging.info(f"Successfully read {len(df)} rows from CSV")
        return df
    except Exception as e:
        logging.error(f"Error reading CSV: {str(e)}")
        return pd.DataFrame()


def create_conversation_format(row: pd.Series) -> List[Dict[str, str]]:
    """Convert a row to conversation format with user prompt and assistant response."""
    user_message = {"content": row["prompt"], "role": "user"}

    assistant_message = {
        "content": (
            row["output"]
            if pd.notna(row["output"])
            and not row["output"].startswith("ERROR:")
            else "I apologize, but I encountered an error generating this activity."
        ),
        "role": "assistant",
    }

    return [user_message, assistant_message]


def create_dataset_csv(results_csv_path: str, output_path: str):
    """Create dataset.csv from results.csv in conversation format."""

    # Read results CSV
    df = read_results_csv(results_csv_path)

    if df.empty:
        logging.error("No data to process")
        return

    # Filter out error rows
    success_df = df[~df["output"].str.startswith("ERROR:", na=False)].copy()
    logging.info(
        f"Filtered to {len(success_df)} successful generations out of {len(df)} total"
    )

    # Create dataset rows
    dataset_rows = []

    for idx, row in success_df.iterrows():
        try:
            conversation = create_conversation_format(row)

            dataset_row = {
                "conversation": json.dumps(conversation, ensure_ascii=False),
                "subject": row["subject"],
                "grade": row["grade"],
                "model": "gemini-2.5-flash",
            }

            dataset_rows.append(dataset_row)

            if (idx + 1) % 1000 == 0:
                logging.info(f"Processed {idx + 1} rows")

        except Exception as e:
            logging.error(f"Error processing row {idx}: {str(e)}")
            continue

    # Create DataFrame
    dataset_df = pd.DataFrame(dataset_rows)

    # Save to CSV
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    dataset_df.to_csv(output_path, index=False, encoding="utf-8")

    logging.info(f"Dataset created with {len(dataset_df)} rows")
    logging.info(f"Saved to: {output_path}")

    # Print summary statistics
    subject_counts = dataset_df["subject"].value_counts()
    grade_counts = dataset_df["grade"].value_counts()

    logging.info("Subject distribution:")
    for subject, count in subject_counts.items():
        logging.info(f"  {subject}: {count}")

    logging.info("Grade distribution:")
    for grade, count in grade_counts.items():
        logging.info(f"  Grade {grade}: {count}")


def main():
    """Main function to create dataset."""
    results_csv_path = "activities/results.csv"
    dataset_csv_path = "data/dataset.csv"

    if not os.path.exists(results_csv_path):
        logging.error(f"Results file not found: {results_csv_path}")
        return

    create_dataset_csv(results_csv_path, dataset_csv_path)


if __name__ == "__main__":
    main()
