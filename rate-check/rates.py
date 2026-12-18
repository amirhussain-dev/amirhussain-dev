import pandas as pd
def clean(df):
    df=df[['service','level','currency','fee','hours']].copy()
    for key in ('service','level','currency'):
        df[key]=df[key].astype('string').str.strip().replace('',pd.NA)
    df.currency=df.currency.str.upper()
    for key in ('fee','hours'):
        df[key]=pd.to_numeric(df[key],errors='coerce')
    df=df.dropna()
    df=df[(df.fee>0)&(df.hours>0)].copy()
    df['rate']=df.fee/df.hours
    return df[(df.rate>0)&(df.rate<float('inf'))]

def compare(rates,quote,hours,costs,fee):
    if hours<=0 or not 0<=fee<100:
        raise ValueError()
    return (quote*(1-fee/100)-costs)/hours, (rates<quote/hours).mean()*100, rates.quantile([.25,.5,.75])*hours
