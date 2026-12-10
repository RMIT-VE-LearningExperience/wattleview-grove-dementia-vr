exec(open("C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/k1.py").read().split("if __name__")[0])
for n,T,s3 in (('I',[-2.5,-2.5,4,3.3,2.6],-4),('J',[-2,-3,4,3.3,2.6],-4),('K',[-3,-2,4,3,3],-4),('L',[-2.5,-2.5,4,4,4],-6),('M',[-2.5,-2.5,4,4,2],-5)):
    report(n,cand(T,s3))
