from alpha_vantage.timeseries import TimeSeries
from alpha_vantage.techindicators import TechIndicators
ts = TimeSeries(key='4UDV1T91NJYW6MUP',output_format='pandas')
ti =TechIndicators(key='4UDV1T91NJYW6MUP',output_format='pandas', indexing_type='integer')
print("Starting...")

# Get json object with the intraday data and another with  the call's metadata

data, meta_data = ti.get_sma('AAPL')
print(data, meta_data)




