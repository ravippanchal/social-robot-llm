import requests
from bs4 import BeautifulSoup # pip install bs4

def scrape_url(url):
    """
    Web Scraper
    ----------
    Method for scraping the PDF url, title, and abstract from the
    Cal Poly Digital Commons senior project website, given the URL.

    Parameters
    ----------
    url : string
        The URL of the senior project.

    Returns
    -------
    pdf_url : string
        The URL of the PDF for the senior project.
    title : string
        The title of the senior project.
    abstract : string
        The abstract, if there is one, of the senior project.

    """
    try:
        # Send a GET request to the webpage
        response = requests.get(url)
        response.raise_for_status()  # Raise an HTTPError for bad responses

        # Parse the HTML content
        soup = BeautifulSoup(response.text, 'html.parser')

        # Extract the title and its URL
        title_div = soup.find('div', {'id': 'alpha'})
        title_tag = None
        title = "Title not found"
        pdf_url = "Title URL not found"

        """
        Upon debugging, I found that there are inconsistencies within finding the HTML for the PDF url and the title.
        There are (currently) two ways I found the PDF and title are stored within the HTML:

        <div id="alpha">
            <!-- FILE: /srv/sequoia/main/data/assets/site/ir_etd/article/article_info.inc (cont) --><div class="element" id="title">
            <h4>Title</h4>
            <p><a href="https://digitalcommons.calpoly.edu/cgi/viewcontent.cgi?article=1372&amp;context=cpesp">PolyFlowBuilder: An Intuitive Tool for Academic Planning at Cal Poly San Luis Obispo</a></p>
        </div>

        <div id="alpha">
            <!-- FILE: /srv/sequoia/main/data/assets/site/ir_etd/article/article_info.inc (cont) --><div class="element" id="title">
            <h1><a href="https://digitalcommons.calpoly.edu/cgi/viewcontent.cgi?article=1067&amp;context=bmedsp">Sense and Avoid UAS Project Final Design Report</a></h1>
        </div>

        The following code accounts for this. This may need to be added to if more inconsistencies are found.
        """
        if title_div:
            # Check for <h1> or <p> containing the title,
            # found that it can differ between the two
            h1_tag = title_div.find('h1')
            p_tag = title_div.find('p')

            if h1_tag and h1_tag.find('a'):
                title_tag = h1_tag.find('a')
            elif p_tag and p_tag.find('a'):
                title_tag = p_tag.find('a')

            if title_tag:
                title = title_tag.get_text(strip=True)
                pdf_url = title_tag['href']

        # Extract the abstract
        abstract_div = soup.find('div', {'id': 'abstract'})
        abstract = abstract_div.find('p').get_text(strip=True) if abstract_div else "Abstract not found"

        return pdf_url, title, abstract

    except Exception as e:
        return f"An error occurred: {e}", None, None

def read_lines_to_array(file_path):
    """
    File Reader
    ----------
    Method for adding the URLs in a file to an array to scrape through.

    Parameters
    ----------
    file_path : string
        The file path of the file.

    Returns
    -------
    lines : string[]
        A string array containing all the URLs in the file.

    """
    lines = []
    with open(file_path, 'r') as file:
        for line in file:
            lines.append(line.strip())  # remove trailing newlines
    return lines
