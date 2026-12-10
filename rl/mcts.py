import math
import numpy as np

class MCTSNode: 
    '''
    A node in MCTS tree
    Attributes:
        parent: parent node
        children: dictionary of children nodes
        N: visit count
        W: total value (The total win/loss score accumulated after all attempts passing through this branch)
        P: Prior probability (The initial probability of selecting this node, provided by the neural network)
        Q: q_value - 'good level' (The estimated value of this node, calculated as W/N)
    Function
        select_child(c_puct): 
            Score = Q + U 
            U: Prioritize the move which has high P(prior value) but low N(visit count)
    '''
    def __init__(self,parent=None, prior=0.0):
        self.parent = parent
        self.children = {}
        self.N = 0
        self.W = 0
        self.P = prior
    
    def is_leaf(self):
        return len(self.children) == 0
    
    def q_value(self):
        if self.N == 0:
            return 0.0
        return self.W / self.N
    
    def select_child(self, c_puct):
        best_score = -float('inf')
        best_action, best_child = None, None
        sqrt_N = math.sqrt(self.N)
        
        for action, child in self.children.items():
            u = c_puct * child.P * (sqrt_N / (1 + child.N))
            score = child.q_value() + u
            
            if score > best_score:
                best_score = score
                best_action = action
                best_child = child
        
        return best_action, best_child
    
class MCTS:
    '''
    Monte Carlo Tree Search
    Attributes:
        model: neural network model
        device: device to run the model
        c_puct: PUCT constant (caculated in MCTSNode.select_child)
        n_simulations: number of simulations (The number of hypothetical matches)
        
    Functions:
        get_action_probs(temp=1.0, add_noise=False): 
            - Model will choose cell with highest N
            - temp is key to make decision:
                - temp == 0 (real match)
                - temp > 0 (practice)
        _simulate(node, env_sim): 
            Step 1: Selection
                - Model use PUCT formular to pick the branch which has highest score, 
                goes deeper until reaching a leaf or match has ended.
            
            Step 2: Expansion
                - At a leaf node which has been founded before, model call get_legal_mask() 
                to all valid cell, and generate valid children for them.
            
            Step 3: Evaluation
                - Model looks at this leaf node and returns:
                    - p: prior probability of each action
                    - v: value of the node
            Step 4: Backpropagation
                - Update this value from leaf to root, N += 1
    '''
    def __init__(self, model, device, c_puct=1.5, n_simulations=200):
        self.model = model
        self.device = device
        self.c_puct = c_puct
        self.n_simulations = n_simulations
    
    def get_action_probs(self, board, temp=1.0, add_noise=False):
        root = MCTSNode()
        
        self._simulate(root, board.clone())
        
        if add_noise == True and len(root.children) > 0:
            alpha = 0.3
            eps = 0.25
            noise = np.random.dirichlet([alpha] * len(root.children))
            
            for (child, n) in zip(root.children.values(), noise):
                child.P = (1 - eps) * child.P + eps * n
        
        for _ in range(max(0, self.n_simulations - 1)):
            env_sim = board.clone()
            self._simulate(root, env_sim)
            
        count = np.zeros(board.size ** 2)
        for action, child in root.children.items():
            count[action] = child.N
            
        if temp == 0:
            best = np.argmax(count)
            prob = np.zeros(len(count))
            prob[best] = 1.0
            return prob
        else:
            count = count ** (1.0 / temp)
            prob = count / np.sum(count)
            
            return prob

    def _simulate(self, node, env_sim):
        
        #Step 1: Selection
        while not node.is_leaf() and not env_sim.done:
            action, node = node.select_child(self.c_puct)
            env_sim.step(action)
        
        #Step 2 & 3: Expansion and evaluation
        if env_sim.done == True:
            # When a player win, winner != 0 and current player remains unchange -> The player who makes this move is winner
            if env_sim.winner == 0:
                value_for_parent = 0.0
            else:
                value_for_parent = 1.0
        else:
            # Predict the next move of next player
            probs, v = self.model.predict(env_sim.encode(), self.device)
            
            mask = env_sim.get_candidate_mask(radius = 2)
            probs = probs * mask

            #Expand valid children
            if sum(probs) > 0:
                probs = probs / sum(probs)
            else:
                probs = mask / sum(mask)
            
            for action in np.flatnonzero(mask):
                node.children[action] = MCTSNode(parent=node, prior=probs[action])
            
            value_for_parent = -v
        
        #Step 4: Backpropagation
        value = value_for_parent
        while node is not None:
            node.N += 1
            node.W += value
            value = -value
            node = node.parent