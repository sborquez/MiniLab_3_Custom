import logging
import os

def setup_logging():
    """
    Setup logging configuration for the MiniLab 3 custom script.
    Logs are written to the logs folder.
    """
    # Get the this file's folder + logs folder
    logs_folder_path = os.path.join(os.path.dirname(__file__), "logs")

    # Create log filename with timestamp
    log_filename = "minilab_3_custom.log"
    log_filepath = os.path.join(logs_folder_path, log_filename)

    # Create logger
    logger = logging.getLogger('minilab_3_custom')
    logger.setLevel(logging.DEBUG)

    # Remove any existing handlers to avoid duplicates
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # Create file handler
    file_handler = logging.FileHandler(log_filepath, mode='w', encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)

    # Create console handler for real-time debugging
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)  # Only show INFO and above in console

    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
        datefmt='%H:%M:%S'
    )

    # Add formatter to handlers
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    # Log initial setup
    logger.info(f"Logging initialized. Log file: {log_filepath}")
    logger.info("MiniLab 3 custom MIDI Remote Script starting...")

    return logger

def get_logger(name=None):
    """
    Get a logger instance for the given name.
    If no name is provided, returns the main logger.
    """
    if name is None:
        return logging.getLogger('minilab_3_custom')
    return logging.getLogger(f'minilab_3_custom.{name}')

# Initialize logging when this module is imported
main_logger = setup_logging()
