
import pandas as pd


def inspect_stock_data(df):

    # Keep the original dataset unchanged
    data = df.copy()

    report = {}

    # 1. Basic dataset information
    report["rows"] = len(data)
    report["columns"] = len(data.columns)
    report["column_names"] = list(data.columns)

    # 2. Identify the date column
    date_names = [
        "date", "datetime", "timestamp", "time"
    ]

    date_column = None

    for column in data.columns:
        if str(column).strip().lower() in date_names:
            date_column = column
            break

    # 3. Identify price-related columns
    price_names = {
        "open": ["open", "opening price"],
        "high": ["high", "highest price"],
        "low": ["low", "lowest price"],
        "close": ["close", "closing price"],
        "adj_close": ["adj close", "adjusted close"],
        "volume": ["volume", "trading volume"],
        "dividends": ["dividends"],
        "stock_splits": ["stock splits", "splits"]
    }

    detected_columns = {}

    for standard_name, possible_names in price_names.items():
        for column in data.columns:
            if str(column).strip().lower() in possible_names:
                detected_columns[standard_name] = column
                break

    # 4. Check date values and frequency
    if date_column is not None:

        dates = pd.to_datetime(
            data[date_column],
            errors="coerce"
        )

        valid_dates = dates.dropna().sort_values()

        report["valid_dates"] = len(valid_dates)
        report["invalid_dates"] = int(dates.isna().sum())

        if len(valid_dates) > 1:

            differences = valid_dates.diff().dropna()

            median_days = differences.median().days

            if median_days <= 2:
                frequency = "Daily (likely)"
            elif median_days <= 10:
                frequency = "Weekly (likely)"
            elif median_days <= 35:
                frequency = "Monthly (likely)"
            else:
                frequency = "Irregular or other frequency"

        else:
            frequency = "Insufficient date records"

        report["frequency"] = frequency

    else:
        report["valid_dates"] = 0
        report["invalid_dates"] = None
        report["frequency"] = "Date column not found"

    # 5. Check duplicate dates
    if date_column is not None:
        report["duplicate_dates"] = int(
            data[date_column].duplicated().sum()
        )
    else:
        report["duplicate_dates"] = None

    # 6. Check missing values
    report["missing_values"] = (
        data.isnull().sum().to_dict()
    )

    # 7. Check numerical data types
    numeric_columns = []
    non_numeric_columns = []

    for column in data.columns:

        if column == date_column:
            continue

        converted = pd.to_numeric(
            data[column],
            errors="coerce"
        )

        if converted.notna().sum() > 0:
            if pd.api.types.is_numeric_dtype(data[column]):
                numeric_columns.append(column)
            else:
                non_numeric_columns.append(column)

    report["numeric_columns"] = numeric_columns
    report["possible_numeric_columns"] = non_numeric_columns

    # 8. Check time series suitability
    issues = []

    if date_column is None:
        issues.append("Date column not found")

    elif report["valid_dates"] < 2:
        issues.append("Not enough valid dates")

    if "close" not in detected_columns and "adj_close" not in detected_columns:
        issues.append("No closing price column found")

    report["detected_price_columns"] = detected_columns
    report["suitability"] = (
        "Suitable for initial time series analysis"
        if not issues
        else "Needs review"
    )

    report["issues"] = issues

    return report

