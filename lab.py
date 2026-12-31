# The first room as a gymnasium: hot air, steps, gaps, corners, foes, a wick that opens
# the way out, and the counterweight down to a cellar, in place of THE HEART. See make lab.
P='pppppp|pppppp'
rooms[0]=mk(0,'moon',right=18,put=[(13,18,HOLE),(13,16,P),(8,17,'##'),(10,16,'##|##'),(20,16,'##|##'),(22,15,'##|##|##'),(3,2,'|'.join(['^^^^']*16)),(4,13,'===='),(9,10,'=='),(14,8,'=='),(19,10,'###'),(25,9,'=='),(24,12,'====='),(26,17,'c'),(20,6,'l'),
 (8,4,'~'*20+'|~'*12),(28,4,'y'),(29,13,'L|L|L|L|L')])
rooms[-1]=mk(0,'chain',top=(13,19),put=[(13,16,P),(3,6,'|'.join(['^^^^']*12)),(8,8,'====='),(24,8,'====='),(24,13,'=====')])
names[0]='THE LAB'; names[-1]='THE CELLAR'; at[-1]=(0,2)
gives[0,'y']='lab'; opens[0]={'L':'lab'}
near[0]=(None,len(rooms)-1,None,1); near[-1]=(0,None,None,None); near[-2]=(None,None,len(rooms)-3,None)
shot=None
