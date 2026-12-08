import pandas as pd,re
def load():
    d=pd.read_csv('../data/creatine_abstracts.csv', dtype=str).fillna('')
    T=d.Title+'. '+d.Abstract
    c=lambda p:T.str.contains(p,case=False,regex=True)
    ct=lambda p:d.Title.str.contains(p,case=False,regex=True)
    d['cre']=c(r'\bcreatine\b(?!\s*[- ]?(?:phospho)?kinase)|\bCrM?\b(?=.{0,20}(?:suppl|group))')
    d['cre_n']=T.str.count(r'(?i)\bcreatine\b(?!\s*[- ]?(?:phospho)?kinase)')
    d['supp']=c(r'creatine[\w\s\-,()+]{0,40}(?:supplement|ingest|monohydrate|load|intake|consum|administ|treat|group)|supplement\w*[\w\s\-,()]{0,60}creatine|(?:received|ingest\w*|consum\w*|given)[\w\s\-,()]{0,60}creatine|\bCrM?\b[\w\s]{0,20}(?:suppl|group)')
    d['muscle']=c(r'muscle mass|lean (?:body |tissue |soft tissue )?mass|lean[- ]tissue|fat[- ]?free (?:body )?mass|\bFFM\b|\bLBM\b|\bLTM\b|muscle thickness|muscle size|hypertroph|cross[- ]sectional area|fib(?:er|re) (?:cross|area|size)|muscle (?:growth|volume|accretion)|body composition|body mass|body weight|appendicular lean|skeletal muscle index')
    d['size']=c(r'muscle mass|lean (?:body |tissue |soft tissue )?mass|lean[- ]tissue|fat[- ]?free (?:body )?mass|\bFFM\b|\bLBM\b|\bLTM\b|muscle thickness|muscle size|hypertroph|cross[- ]sectional area|fib(?:er|re) (?:cross|area|size)|muscle (?:growth|volume|accretion)|appendicular lean')
    d['review']=ct(r'review|meta-analy|position stand|misconception|perspective|guideline|consensus|update|bayesian network|overview')|c(r'this (?:narrative |systematic |scoping |mini[- ])?review|meta-analys[ie]s|we (?:reviewed|searched)|literature (?:search|review)|PubMed')
    d['animal']=c(r'\b(?:rats?|mice|mouse|murine|broilers?|pigs?|piglets?|bass|fish|chicks?|chickens?|horses?|dogs?|bovine|cattle|steers|lambs?|zebrafish|C2C12|myotubes|in vitro|cell culture)\b')
    d['d3']=c(r'D3[- ]?\W?cr|d ?3 ?-? ?creatine|methyl-d|deuterated|creatine.{0,15}dilution|D3Cr')
    d['human']=c(r'participants|subjects|volunteers|patients|\bmen\b|\bwomen\b|\bmales?\b|\bfemales?\b|adults|athletes|players|children|elderly|individuals')
    d['placebo']=c(r'placebo|control group|controls?\b|maltodextrin|dextrose|\bPLA?\b')
    d['rand']=c(r'randomi[sz]|randomly|double[- ]blind')
    d['n']=c(r'\bn\s*=\s*\d+|\b(?:\d+|ten|twelve|fourteen|fifteen|sixteen|eighteen|nineteen|twenty|thirty|forty|fifty)[\w\s\-,()]{0,50}(?:participants|subjects|men|women|males|females|adults|athletes|players|patients|volunteers|individuals)')
    d['dur']=c(r'\b(?:\d+|one|two|three|four|five|six|seven|eight|ten|twelve|\w+teen)[- ]?(?:wk|weeks?|days?|d\b|months?|mo\b|years?|yr)')
    d['dose']=c(r'\d\s*g(?:rams?)?\b(?:\s*(?:/|·|\.|per|\*|x|×|of|-1|daily|d\b|day|kg))|\d\s*g\s')
    d['rt']=c(r'resistance|strength training|weight training|training program')
    d['num']=c(r'\d+(?:\.\d+)?\s*(?:kg|%|cm|mm)')
    d['age']=c(r'\d+\s*(?:±|\+/-)?[\d.\s]*\s*(?:years|yr|y\b)|aged')
    d['method']=c(r'DXA|DEXA|dual[- ]energy|bioelectric|bioimpedance|ultraso|MRI|magnetic resonance|skinfold|hydrostatic|underwater|plethysm|Bod ?Pod|biops|tomograph')
    d['load']=c(r'loading|20\s*g')
    d['pv']=c(r'\bp\s*[<=>≤]')
    d['sdv']=c(r'±|\+/-|\bSD\b|\bCI\b')
    d['primary']=d.cre&d.supp&d.human&~d.review&~d.animal&~d.d3
    return d
