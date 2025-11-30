from enum import Enum


class ColumnNames(Enum):
    """Column names for data sources."""

    # Actual expenses columns
    EXPENSE_AMOUNT = "Total "
    EXPENSE_DESCRIPTION = "description"
    EXPENSE_NAME = "name"
    EXPENSE_DATE = "Date Available "

    # Planned expenses columns
    PLANNED_EXPENSE_AMOUNT = "amount"
    PLANNED_EXPENSE_DESCRIPTION = "What"
    PLANNED_EXPENSE_NAME = "Payee"
    PLANNED_EXPENSE_DATE = "date"

    # Income columns
    INCOME_AMOUNT = "amount Transferable "
    INCOME_DATE_AVAILABLE = "Date Available "
    INCOME_DATE_EARNED = "Work Date"
    INCOME_DESCRIPTION = "description"
    INCOME_NAME = "name"
    INCOME_TRANSFER_FLAG = "transfer "
