class config:

    # Detection thresholds
    NUMERIC_THRESHOLD = 0.60
    TEXT_THRESHOLD = 0.80
    DATE_THRESHOLD = 0.80

    # Validation
    MAX_MISSING_PERCENTAGE = 0.50

    # Export
    EXPORT_INDEX = False

    # Cleaning options
    REMOVE_DUPLICATES = True
    TRIM_WHITESPACE = True
    CLEAN_TEXT = True
    CONVERT_DATES = True
    CONVERT_NUMBERS = True
    QUIET = False