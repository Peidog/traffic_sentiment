import requests
import csv
import time


def get_data():
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36 Edg/143.0.0.0',
        'Cookie': 'uid=CgqATmlSNMl0p0PGA2AVAg==; br-client=0d399d16-e055-43c2-84ec-9d861b0aa021; cookie_name=118.181.166.207.1766995259904277; sensorsdata2015jssdkcross=%7B%22distinct_id%22%3A%2219b691f8d97f57-08bf29a644ad7d-4c657b58-1327104-19b691f8d98181d%22%2C%22first_id%22%3A%22%22%2C%22props%22%3A%7B%22%24latest_traffic_source_type%22%3A%22%E7%9B%B4%E6%8E%A5%E6%B5%81%E9%87%8F%22%2C%22%24latest_search_keyword%22%3A%22%E6%9C%AA%E5%8F%96%E5%88%B0%E5%80%BC_%E7%9B%B4%E6%8E%A5%E6%89%93%E5%BC%80%22%2C%22%24latest_referrer%22%3A%22%22%7D%2C%22%24device_id%22%3A%2219b691f8d97f57-08bf29a644ad7d-4c657b58-1327104-19b691f8d98181d%22%2C%22identities%22%3A%22eyIkaWRlbnRpdHlfYW5vbnltb3VzX2lkIjoiMTliNjkxZjhkOTdmNTctMDhiZjI5YTY0NGFkN2QtNGM2NTdiNTgtMTMyNzEwNC0xOWI2OTFmOGQ5ODE4MWQiLCIkaWRlbnRpdHlfY29va2llX2lkIjoiMTliNjkxZmVjYTcxYjU1LTBhMjdiMzA2NDAzMTcxOC01NzA0MzEzZS00MDA3NjAtMTliNjkxZmVjYTgxMzZjIn0%3D%22%2C%22history_login_id%22%3A%7B%22name%22%3A%22%22%2C%22value%22%3A%22%22%7D%7D; br-session-2753=0ec381db-659c-48b3-b4a9-9daffb2be45a|1767062187453|1767062769159|42'
    }
    params = {
        'start_index': '0',
        'rn': '15'
    }
    url = 'https://m.chinaso.com/v5/general/v1/search?q=%E4%BA%A4%E9%80%9A'
    res = requests.get(url=url, headers=headers, params=params).json()
    # print(res)
    items = res['data']['data']
    # print(items)
    all_news = []

    for item in items:
        title = item['title']
        snippet = item['snippet']
        source = item['source']
        timestamp = item['timestamp']
        url = item['url']
        reporter = item.get('reporter')
        all_news.append([title, snippet, source, timestamp, url, reporter])

    print(all_news)
        


def main():
    get_data()


if __name__ == "__main__":
    main()