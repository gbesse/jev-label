# Purpose: Selection strategies, holdout isolation, durable review and evaluation.
import json,math,random
from datetime import datetime,timezone
from pathlib import Path
from statistics import NormalDist
def split_holdout(rows,fraction=.2,seed=7):
 ids=list(range(len(rows)));random.Random(seed).shuffle(ids);n=round(len(rows)*fraction);held=set(ids[:n]);return [r for i,r in enumerate(rows) if i not in held],[r for i,r in enumerate(rows) if i in held]
def _entropy(dist):return -sum(p*math.log(p,2) for p in dist.values() if p>0)
def score(row,strategy,threshold=.5):
 probs=row.get('probabilities',{})
 if strategy=='uncertainty':return -abs(row['probability']-threshold)
 if strategy=='margin':
  values=sorted(probs.values(),reverse=True);return -(values[0]-values[1])
 if strategy=='entropy':return _entropy(probs)
 if strategy=='committee':
  votes=row['committee'];mean=sum(votes)/len(votes);return sum((x-mean)**2 for x in votes)/len(votes)
 if strategy=='random':return 0
 raise ValueError('Unknown strategy')
def select(rows,strategy,budget,*,holdout_ids=(),seed=7,threshold=.5):
 if isinstance(budget,bool) or not isinstance(budget,int) or budget<0:raise ValueError('budget must be a non-negative integer')
 held_out = set(holdout_ids)
 eligible=[r for r in rows if r['id'] not in held_out]
 if strategy=='random':eligible=list(eligible);random.Random(seed).shuffle(eligible);return eligible[:budget]
 return sorted(eligible,key=lambda r:(-score(r,strategy,threshold),str(r['id'])))[:budget]
class FakeJev:
 def __init__(self):self.calls=[]
 def judge(self,state,questions):self.calls.append((state,questions));return [state.get('fixture',.5+i*.1) for i in range(len(questions))]
def prelabel(rows,questions,provider):
 output=[]
 for row in rows:
  answers=provider.judge({'text':row['text'],'fixture':row.get('fixture',.5)},questions);output.append({**row,'committee':answers,'probability':answers[0]})
 return output
def write_label(path,row,label,labeler):
 record={'id':row['id'],'label':label,'labeler':labeler,'timestamp':datetime.now(timezone.utc).isoformat(),'model_answer':row.get('probability')}
 with Path(path).open('a') as h:h.write(json.dumps(record)+'\n')
 return record
def resume_ids(path):
 p=Path(path);return {json.loads(x)['id'] for x in p.read_text().splitlines()} if p.exists() else set()
def wilson(k,n,confidence=.95):
 z=NormalDist().inv_cdf((1+confidence)/2);p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d;return max(0,c-h),min(1,c+h)
def _binary_evaluation_rows(rows,threshold=None):
 error='Évaluation binaire invalide / Invalid binary evaluation / Evaluación binaria inválida'
 if not isinstance(rows,list)or not rows or len(rows)>100000:raise ValueError(error)
 if threshold is not None and(type(threshold)not in(int,float)or not math.isfinite(threshold)or not 0<=threshold<=1):raise ValueError(error)
 for row in rows:
  label=row.get('label');p=row.get('probability')
  if type(label)not in(bool,int)or label not in(0,1)or type(p)not in(int,float)or not math.isfinite(p)or not 0<=p<=1:raise ValueError(error)
 return rows

def fit_threshold(tuning):
 _binary_evaluation_rows(tuning)
 by_probability = {}
 correct = 0
 for row in tuning:
  probability = row['probability']
  positive = bool(row['label'])
  correct += positive
  by_probability[probability] = by_probability.get(probability, 0) + (1 if not positive else -1)
 candidates = sorted(by_probability)
 best_threshold, best_correct = candidates[0], correct
 for threshold, previous in zip(candidates[1:], candidates):
  correct += by_probability[previous]
  if correct > best_correct:
   best_threshold, best_correct = threshold, correct
 return best_threshold
def evaluate(rows,threshold=.5):
 _binary_evaluation_rows(rows,threshold)
 classes=sorted({r['label'] for r in rows});correct=sum((r['probability']>=threshold)==bool(r['label']) for r in rows);metrics={}
 for c in classes:
  tp=sum(r['label']==c and (r['probability']>=threshold)==bool(c) for r in rows);pred=sum((r['probability']>=threshold)==bool(c) for r in rows);actual=sum(r['label']==c for r in rows);metrics[str(c)]={'precision':tp/pred if pred else None,'recall':tp/actual if actual else None,'recall_interval':wilson(tp,actual) if actual else None}
 return {'accuracy':correct/len(rows),'accuracy_interval':wilson(correct,len(rows)),'classes':metrics}
def simulate(rows,strategies,step=20,budget=None,seed=7):
 budget=budget or len(rows);curves={}
 for strategy in strategies:
  order=select(rows,strategy,budget,seed=seed);curves[strategy]=[{'labels':n,'mean_positive':sum(bool(r['label']) for r in order[:n])/n} for n in range(step,len(order)+1,step)]
 return curves
