# Contents of the file: /FinSmart_Advisor/src/ui/styles.py

class Styles:
    # General styles
    BUTTON_STYLE = """
        QPushButton {
            background-color: #4CAF50; /* Green */
            border: none;
            color: white;
            padding: 15px 32px;
            text-align: center;
            text-decoration: none;
            display: inline-block;
            font-size: 16px;
            margin: 4px 2px;
            cursor: pointer;
            border-radius: 8px;
            transition: background-color 0.3s;
        }
        QPushButton:hover {
            background-color: #45a049;
        }
    """

    LABEL_STYLE = """
        QLabel {
            font-size: 14px;
            color: #333;
        }
    """

    INPUT_STYLE = """
        QLineEdit {
            border: 2px solid #ccc;
            border-radius: 5px;
            padding: 10px;
            font-size: 14px;
        }
        QLineEdit:focus {
            border: 2px solid #4CAF50;
        }
    """

    CARD_STYLE = """
        QWidget {
            background-color: #fff;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
        }
    """

    # Dark mode styles
    DARK_MODE = {
        "background": "#2E2E2E",
        "text": "#FFFFFF",
        "button": "#4CAF50",
        "button_hover": "#45a049",
        "input_border": "#555555",
        "card_background": "#3A3A3A",
    }

    # Light mode styles
    LIGHT_MODE = {
        "background": "#FFFFFF",
        "text": "#333333",
        "button": "#4CAF50",
        "button_hover": "#45a049",
        "input_border": "#CCCCCC",
        "card_background": "#FFFFFF",
    }