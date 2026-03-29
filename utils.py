from config import config

class Utils:
    # theatre : theatreID
    locations = {
        "SILVERCITY BRAMPTON CINEMAS": 7411
    }
    SHOWTIMES_ENDPOINT = "https://apis.cineplex.com/prod/cpx/theatrical/api/v1/showtimes"
    PARAMS = {
        "language": "en",
        "locationId": config.location,
        "date": config.date,
        "filmId": config.filmID
    }
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:148.0) Gecko/20100101 Firefox/148.0",
        "Accept": "*/*",
        "Accept-Language": "en",
        "Referer": "https://www.cineplex.com/",
        "Ocp-Apim-Subscription-Key": "dcdac5601d864addbc2675a2e96cb1f8",
        "CCToken": "undefined",
        "Origin": "https://www.cineplex.com",
        "Sec-GPC": "1",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site"
    }

utils = Utils()