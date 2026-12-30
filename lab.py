# The first room as a gymnasium: steps, gaps, corners, foes, hot air, and a wick that opens the way out. See make lab.
rooms[0]=mk(0,'moon',right=18,put=[(10,17,'##'),(13,16,'##|##'),(16,15,'##|##|##'),(3,2,'|'.join(['^^^^']*16)),(4,13,'===='),(9,10,'=='),(14,8,'=='),(19,10,'###'),(25,9,'=='),(23,13,'===='),(22,17,'c'),(20,6,'l'),
 (8,4,'~'*20+'|~'*12),(28,4,'y'),(29,13,'L|L|L|L|L')])
names[0]='THE LAB'
gives[0,'y']='lab'; opens[0]={'L':'lab'}
shot=None
