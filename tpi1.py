#STUDENT NAME:
#STUDENT NUMBER:

#DISCUSSED TPI-1 WITH: (names and numbers):


from tree_search import *
from strips import *
from blocksworld2 import *

class MyNode(SearchNode):

    def __init__(self,state,parent,arg3=None,arg4=None,arg5=None,arg6=None):
        super().__init__(state,parent)
        #ADD HERE ANY CODE YOU NEED

class MyTree(SearchTree):

    def __init__(self,problem, strategy='breadth'):
        super().__init__(problem,strategy)
        #ADD HERE ANY CODE YOU NEED

    def hybrid_add_to_open(self,lnewnodes):
        #IMPLEMENT HERE
        pass

    def search2(self):
        # IMPLEMENT HERE
        pass

    def bipolar_search(self):
        # IMPLEMENT HERE
        pass

    # if needed, auxiliary methods can be added here


class MySTRIPS(STRIPS):

    def get_instanciations(self,op,state):
        # IMPLEMENT HERE
        pass

    # if needed, auxiliary methods can be added here
