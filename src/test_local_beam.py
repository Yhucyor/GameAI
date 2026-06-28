import sys
sys.path.append('d:/Tom_and_Jerry/GameAI/src')
from core.game_engine import GameEngine
from agents.algorithms.group_3_local_search.local_beam_search_agent import LocalBeamSearchAgent

engine = GameEngine("d:/Tom_and_Jerry/GameAI/src/maps/levels/level_3.json")
agent = LocalBeamSearchAgent()
path = agent._local_beam_search(engine.state)
print("Path returned by LocalBeamSearchAgent:")
print(path)
