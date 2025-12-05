import re
import numpy as np
import pandas as pd
import datetime

d = open("data.txt","r").read().rstrip().split("\n")

df = pd.concat([pd.DataFrame({k: [v] for k,v in zip(["month", "day", "hour", "minute", "note"], re.match('\[1518-([0-9][0-9])-([0-9][0-9]) ([0-9][0-9]):([0-9][0-9])\] (.*)', x).groups())}) for x in d], ignore_index=True).sort_values(["month", "day", "minute"])

print(df.shape)
print(df.head(30))

for k in ["month", "day", "hour", "minute"]:
    df[k] = df[k].astype('int')

print(df.tail(30))

df['date'] = df.apply(lambda x: datetime.datetime(1518, x.month, x.day, x.hour, x.minute), axis=1)

df.loc[df['date'].apply(lambda x: x.hour) == 23, 'date'] = df.loc[df['date'].apply(lambda x: x.hour) == 23, 'date']+datetime.timedelta(hours=1)

df.loc[df.hour == 23, 'day'] = df.loc[df.hour == 23, 'day'] + 1

print(df.head(30))
print(df.loc[(df.month==2) & (df.day==29), :])

df["Guard"] = df.note.apply(lambda x: "Guard" in x)

df["Guard_ID"] = df.loc[df.Guard, 'note'].apply(lambda x: re.match('Guard #([0-9]+).*', x).groups()[0])

print(df.head())

df["date_day"] = df.date.apply(lambda x: x.date())

print(df.head())

g = df.groupby('date_day').apply(lambda x: x.Guard_ID.values[x.Guard][0])
print(g)

print(g.to_frame().rename(columns={0: 'Guard_IDID'}))

print(df.merge(
    df.groupby('date_day').apply(
        lambda x: x.Guard_ID.values[x.Guard][0]).to_frame().rename(columns={0: 'Guard_IDID'}
    ),
    on="date_day"
))

def f(shift):
    gaurd = shift.Guard_ID.values[shift.Guard][0]
    times = shift.loc[~shift.Guard, :]
    n = int(times.shape[0])
    assert (n % 2) == 0
    # print(times.note.values[list(range(0,n,2))])
    assert (times.note.values[list(range(0,n,2))] == "falls asleep").sum() == (n/2)
    # print(times.note.values[list(range(1,n,2))])
    assert (times.note.values[list(range(1,n,2))] == "wakes up").sum() == (n/2)
    asleep = np.zeros(60)
    for i in range(0,n,2):
        asleep[times.minute.values[i]:times.minute.values[i+1]] += 1
    if n>0:
        assert asleep.sum() > 0
        assert asleep.max() == 1
    return pd.Series({"id": gaurd, "dt": times.shape[0], "asleep": asleep, "total": asleep.sum()})

summed = df.groupby('date_day').apply(f)
print(summed)

print(summed.groupby("id").agg({"total": "sum"}))

print(summed.groupby("id").agg({"total": "sum"})["total"].max())

print(summed.groupby("id").agg({"total": "sum"}).loc[
    summed.groupby("id").agg({"total": "sum"})["total"]==summed.groupby("id").agg({"total": "sum"})["total"].max(),:])

print(summed.loc[summed.id=="2251",:])

mat = np.zeros((int(summed.loc[summed.id=="2251",:].shape[0]),60))
print(mat)

for i in range(int(summed.loc[summed.id=="2251",:].shape[0])):
    mat[i,:] = summed.loc[summed.id=="2251",'asleep'].iloc[i]

print(mat.sum(axis=0))

print(np.arange(60)[mat.sum(axis=0) == mat.sum(axis=0).max()])

print(42*2251)

# part 2

def h(x):
    mat = np.zeros((int(x.shape[0]),60))
    for i in range(int(x.shape[0])):
        mat[i,:] = x.loc[:,'asleep'].iloc[i]
    return pd.Series({"max": mat.sum(axis=0).max(),
                      "minute": np.arange(60)[mat.sum(axis=0).max() == mat.sum(axis=0)][0]})

print(summed.groupby("id").apply(h).sort_values("max"))

print(1499*34)
