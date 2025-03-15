import requests
from io import BytesIO
import pdfplumber # pip install pdfplumber

def get_pdf_text(url):
    """
    PDF Text Converter
    ----------
    Method for converting the PDF file, stored in a URL,
    to a string.

    Parameters
    ----------
    url : string
        The URL of the PDF of the senior project.

    Returns
    -------
    text : string
        The text content of the PDF.

    """
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36 Edg/133.0.0.0'})
        response.raise_for_status()
        pdf_file = BytesIO(response.content)

        with pdfplumber.open(pdf_file) as pdf:
            text = ""
            for page in pdf.pages:
                text += page.extract_text()

        return text
    except requests.exceptions.RequestException as e:
        return f"Error fetching PDF: {e}"
    except Exception as e:
        return f"Error processing PDF: {e}"
