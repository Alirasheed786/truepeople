import http
import pandas as pd
from urllib import parse
from bs4 import BeautifulSoup
from scrapingbee import ScrapingBeeClient
import sys

http.client._MAXHEADERS = 1000
API_KEY = "Q5TJ3KD23CC70O12NOI8TQ28GBFJZR3Z6AM7WCFY4ULMIAOSA29XNUWW26BZ4V4Z8M6ZZI349E1UJA4F"

def get_request(api_key, url):
    client = ScrapingBeeClient(api_key)
    
    response = client.get(
        url,
        params={ 
            "block_resources": "false",
            "premium_proxy": "true",
            "stealth_proxy": "true", 
            'country_code':'us'
        },  
    )
    
    return response

def make_urls(input_file):
    df = pd.read_csv(input_file)
    
    # Create an empty DataFrame to store the URLs
    url_df = pd.DataFrame(columns=['URL'])
    
    # Iterate over the rows of the DataFrame
    for index, row in df.iterrows():
        # Get the address components from the DataFrame
        street_address = row['Owner Mailing Address']
        city = row['Owner Mailing City']
        state = row['Owner Mailing State']
        zip_code = row['Owner Mailing Zip']
        
        # Format the address components for the URL
        formatted_street_address = parse.quote(street_address)
        formatted_citystatezip = parse.quote(f"{city},{state}")
        
        # Construct the URL
        url = f"https://www.truepeoplesearch.com/resultaddress?streetaddress={formatted_street_address}&citystatezip={formatted_citystatezip}"
        
        # Create a temporary DataFrame for the URL
        temp_df = pd.DataFrame({'URL': [url]})
        
        # Concatenate the temporary DataFrame with the main DataFrame
        url_df = pd.concat([url_df, temp_df], ignore_index=True)
    
    # Save the DataFrame to a CSV file
    url_df.to_csv("urls.csv", index=False)

def get_person_urls_wrapper(url, address, city, state, zip_code, owner_first_name, owner_last_name, url_df):
    base_url = "https://www.truepeoplesearch.com"
    
    response = get_request(API_KEY, url)
    
    soup = BeautifulSoup(response.text, "html.parser")
    
    cards = soup.select('div[data-detail-link^="/find/person/"]')
    for card in cards:
        name = card.find('div', {'class': 'h4'}).text.strip()
        name_sp = name.split(" ")
        first_name = name_sp[0]
        last_name = name_sp[-1]
        
        if first_name in owner_first_name and last_name in owner_last_name:
            href = card.find('a').get('href')
            link = f"{base_url}{href}"        
            return link
    
    next_page = soup.find(id="btnNextPage")
    if next_page:
        href = next_page.get("href")
        link = f"{base_url}{href}"
        get_person_urls_wrapper(link, address, city, state, zip_code, owner_first_name, owner_last_name, url_df)

def get_data(url, row):
    response = get_request(API_KEY, url)
    soup = BeautifulSoup(response.text, "html.parser")
    
    row_dict = row.to_dict()  # Convert row to dictionary
    
    elements = soup.find_all('a', attrs={'data-link-to-more': 'phone'})[:-1]
    for index, value in enumerate(elements, start=1):
        phone_number = value.find('span').text
        phone_type = value.find_next_sibling('span').text
        if index == 1:
            last_reported = value.find_next_sibling('div').find_all('span')[1].text
        else:
            last_reported = value.find_next_sibling('div').find_all('span')[0].text
    
        row_dict[f'Phone{index}'] = phone_number
        row_dict[f'Phone{index}_type'] = phone_type
        row_dict[f'Phone{index}_last_reported'] = last_reported
    
    return row_dict

def main(input_file, output_file):
    make_urls(input_file)
    
    input_df = pd.read_csv(input_file)
    urls_df = pd.read_csv("urls.csv")
    input_df['URL'] = urls_df['URL']
    person_urls = []
    
    # Get person URLs
    for index, row in input_df.iterrows():
        url = get_person_urls_wrapper(
            row['URL'],
            row['Owner Mailing Address'],
            row['Owner Mailing City'],
            row['Owner Mailing State'],
            row['Owner Mailing Zip'],
            row['Owner 1 First Name'],
            row['Owner 1 Last Name'],
            None
        )
        person_urls.append(url)
    
    # Create list to store all person data
    all_person_data = []
    
    # Get data for each person
    for index, row in input_df.iterrows():
        if person_urls[index]:  # Check if URL exists
            person_data = get_data(person_urls[index], row)
            all_person_data.append(person_data)
    
    # Create final DataFrame from all person data
    final_df = pd.DataFrame(all_person_data)
    
    # Add URLs to final DataFrame
    final_df['URL'] = person_urls
    
    # Fill NaN values with empty string
    final_df = final_df.fillna('')
    
    # Save to CSV
    final_df.to_csv(output_file, index=False)

if __name__ == "__main__":
    main("Test.csv", "sample.csv")
