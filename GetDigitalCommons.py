import WebScraping as ws
import PDFReader as pdfread

def main():
    """
    Main
    --------------
    Scrapes the senior project website for the PDF URL,
    title, and abstract for each senior project.

    """
    url_file = "senior_project_urls.txt"
    urls = ws.read_lines_to_array(url_file)

    project_info_file = open("project_info.txt", "w")
    pdf_file = open("pdf_links.txt", "w")

    index = 0
    while index < len(urls):
        url = urls[index] # URL of the webpage to scrape

        # Put the PDF URL, title, and abstract in a file
        pdf_url, title, abstract = ws.scrape_url(url)
        project_info_file.write(f"Title: {title}\n")
        project_info_file.write(f"\tAbstract: {abstract}\n")
        project_info_file.write(f"\tPDF URL: {pdf_url}\n\n")

        pdf_file.write(pdf_url)
        pdf_file.write("\n")
        index += 1

    pdf_file.close()

    # PDF reader
    # TODO: Replace the current URL with the PDF of the chosen project by the AI.
    # This URL is currently here just to test the program.
    url = "https://digitalcommons.calpoly.edu/cgi/viewcontent.cgi?article=1372&context=cpesp"
    pdf_text = pdfread.get_pdf_text(url)

    if pdf_text:
        pdf_data = open("pdf_data.txt", "w")
        pdf_data.write(pdf_text)
        pdf_data.close()

if __name__ == '__main__':
    main()