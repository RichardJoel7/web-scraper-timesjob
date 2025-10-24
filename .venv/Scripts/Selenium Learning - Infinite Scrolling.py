import pandas as pd
import time

from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium import webdriver

path = '../chromedriver-win64/chromedriver.exe'
web = 'https://m.timesjobs.com/mobile/jobs-search-result.html?txtKeywords=sql&cboWorkExp1=16&txtLocation=Chennai'
option = Options()
service = Service(executable_path=path)
driver = webdriver.Chrome(service=service, options=option)
driver.get(web)
driver.maximize_window()
time.sleep(5)


def scrape():
    height = driver.execute_script("return document.documentElement.scrollHeight")
    job_list = []
    while True:
        driver.execute_script("window.scrollTo(0,document.documentElement.scrollHeight)")
        time.sleep(5)
        new_height = driver.execute_script("return document.documentElement.scrollHeight")
        if new_height == height:
            break
        height = new_height
    container = driver.find_elements(by="css selector" ,value= ".srp-job-bx")
    for job in container:
        job_title = job.find_element(by='tag name', value='h3').text.strip()
        comp = job.find_element(by="css selector", value=".srp-comp-name").text.strip()
        published = job.find_element(by="css selector", value=".posting-time").text.strip()
        skills = job.find_element(by="css selector", value=".srp-keyskills").text.strip()
        loc = job.find_element(by="css selector", value=".srp-loc").text.strip()
        exp = job.find_element(by="css selector", value=".srp-exp").text.strip()
        sal = job.find_element(by="css selector", value=".srp-sal").text.strip()
        a_element = job.find_element(by="css selector", value="h3 a")
        link = a_element.get_attribute("href")


        job_data = {
            "Company": comp,
            "Title": job_title,
            "Location": loc,
            "Experience": exp,
            "skills": skills,
            "Published": published,
            "Salary":sal,
            "Apply Link": link
        }
        job_list.append(job_data)
    df = pd.DataFrame(job_list)
    converted_days = []
    for pub in df["Published"]:
        pub = pub.strip()
        if "h" in pub:
            try:
                num = int(pub.split("h")[0])
                days_val = int(num / 24)  # convert hours → days (int)
            except ValueError:
                days_val = 0
        elif "day" in pub:
            try:
                num = int(pub.split(" ")[0])
                days_val = int(num)
            except ValueError:
                days_val = 0
        else:
            days_val = 0
        converted_days.append(days_val)

    df["Days"] = converted_days

    # Add recommendation column based on days
    recommendation = []
    for d in df["Days"]:
        if d <= 2:
            recommendation.append("High")
        elif 2 < d <= 7:
            recommendation.append("Medium")
        else:
            recommendation.append("Low")

    df["Recommended based on posted date"] = recommendation
    df.to_csv("Jobs.csv",index=False,encoding='utf-8-sig')
    print("Jobs Stored in Jobs.csv")
    driver.quit()


if __name__ == '__main__':
    scrape()