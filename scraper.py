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

def get_data(url, offer, balance, market_value, ugly_rating, square_feet, address, city, state, zip, full_prop, owner1_first_name, owner1_last_name, owner2_first_name, owner2_last_name, both_names, mailing_address, mailing_city, mailing_state, mailing_zip, city_state_zip, county, parcel_id, year_built, no_of_stories, garage_type, owner_type, owner_occupied, vacant, tax_amount, assessment_year, assessed_value, assessed_land_value, market_improvement_value):
     # Get the address components from the DataFrame
    mailing_address = address
    mailing_city = city
    mailing_state = state
    mailing_zip = str(zip)

    response = get_request(API_KEY, url)
    soup = BeautifulSoup(response.text, "html.parser")

    person_data = {
        "OFFER": [offer],
        "Balance": [balance], 
        "Market Value": [market_value], 
        "UGLY RATING": [ugly_rating], 
        "Living Square Feet": [square_feet], 
        "Address": [address],
        "City": [city],
        "State": [state],
        "Zip": [zip],
        "Full Prop": [full_prop],
        "Owner 1 First Name": [owner1_first_name],
        "Owner 1 Last Name": [owner1_last_name],
        "Owner 2 First Name": [owner2_first_name],
        "Owner 2 Last Name": [owner2_last_name],
        "Both Names": [both_names],
        "Mailing Address": [mailing_address],
        "Mailing City": [mailing_city],
        "Mailing State": [mailing_state],
        "Mailing Zip": [mailing_zip],
        "City state zip": [city_state_zip],
        "County": [county],
        "Parcel ID": [parcel_id],
        "Legal Description": [parcel_id],
        "Year Built": [year_built],
        "# of Stories": [no_of_stories],
        "Garage Type": [garage_type],
        "Ownership Length (Months)": [garage_type],
        "Owner Type": [owner_type],
        "Owner Occupied": [owner_occupied],
        "Vacant?": [vacant],
        "Tax Amount": [tax_amount],
        "Assessment Year": [assessment_year],
        "Assessed Total Value": [assessed_value],
        "Assessed Land Value": [assessed_land_value],
        "Market Improvement Value": [market_improvement_value]
    }

    try:
        name = soup.find(name="h1").text
    except AttributeError:   
        return person_data
    
    elements = soup.find_all('a', attrs={'data-link-to-more': 'phone'})[:-1]
    for index, value in enumerate(elements, start=1):
        phone_number = value.find('span').text
        phone_type = value.find_next_sibling('span').text
        if index == 1:
            last_reported = value.find_next_sibling('div').find_all('span')[1]
        else:
            last_reported = value.find_next_sibling('div').find_all('span')[0]
    
        person_data.update(
            {
                f"Phone{index}": phone_number
            }
        )
        person_data.update(
            {
                f"Phone{index}_type": phone_type
            }
        )
        person_data.update(
            {
                f"Phone{index}_last_reported": last_reported
            }
        )

    return person_data

def main(input_file, output_file):
    make_urls(input_file)

    url_df = pd.DataFrame(columns=['URL', 'Owner Mailing Address', 'Owner Mailing City', 'Owner Mailing State'])

    input_df = pd.read_csv(input_file)
    urls_df = pd.read_csv("urls.csv") 
    input_df['URL'] = urls_df['URL']
    person_urls = []
    for index, row in input_df.iterrows():
        url = get_person_urls_wrapper(row['URL'], row['Owner Mailing Address'], row['Owner Mailing City'], row['Owner Mailing State'], row['Owner Mailing Zip'], row['Owner 1 First Name'], row['Owner 1 Last Name'], url_df)
        person_urls.append(url)

    # df = pd.read_csv("urls2.csv")
    final_df = pd.DataFrame(columns=["Name"])    
    for index, url in enumerate(person_urls):
        person_data = get_data(
            url,
            input_df['OFFER'][index],
            input_df['Balance'][index],
            input_df['Market Value'][index],
            input_df['UGLY RATING'][index],
            input_df['Living Square Feet'][index],
            input_df['Address'][index],
            input_df['City'][index],
            input_df['State'][index],
            input_df['Zip'][index],
            input_df['Full Prop'][index],
            input_df['Owner 1 First Name'][index],
            input_df['Owner 1 Last Name'][index],
            input_df['Owner 2 First Name'][index],
            input_df['Owner 2 Last Name'][index],
            input_df['Both Names'][index],
            input_df['Owner Mailing Address'][index],
            input_df['Owner Mailing City'][index],
            input_df['Owner Mailing State'][index],
            input_df['Owner Mailing Zip'][index],
            input_df['City state zip'][index],
            input_df['County'][index],
            input_df['Parcel ID'][index],
            input_df['Legal Description'][index],
            input_df['Year Built'][index],
            input_df['# of Stories'][index],
            input_df['Garage Type'][index],
            input_df['Ownership Length (Months)'][index],
            input_df['Owner Type'][index],
            input_df['Vacant?'][index],
            input_df['Tax Amount'][index],
            input_df['Assessment Year'][index],
            input_df['Assessed Total Value'][index],
            input_df['Assessed Land Value'][index],
            input_df['Assessed Improvement Value'][index],
            input_df['Market Land Value'][index],
            input_df['Market Improvement Value'][index],
            )
        temp_df = pd.DataFrame(data=person_data)
        final_df = final_df.merge(right=temp_df, how='outer')

    final_df['URL'] = person_urls
    final_df.to_csv(output_file)
