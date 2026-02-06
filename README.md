🤖 NeuroEvolution: Autonomous AI Survival Simulation
A real-time visual simulation built with Pygame and NumPy, where autonomous agents (Figures) are controlled by simple neural networks. The project demonstrates Reinforcement Learning concepts and Genetic Algorithms through a "survival of the fittest" ecosystem.
🧠 The Brain (Neural Architecture)
Each agent possesses a unique feed-forward neural network:
Inputs (7 Neurons): HP level, weapon status, target distance, self-coordinates, and relative positioning.
Processing: A weight matrix (2x7) processed via NumPy using a tanh activation function.
Outputs (2 Neurons): Decisions for Steering Angle and Movement Speed.
Evolutionary Loop: When an agent dies, the most successful brain (based on resources collected) is cloned and mutated (±15% weight variance) to create the next generation.
🎮 Simulation Features
Dynamic Ecosystem: Agents hunt for 5 resource types (Biomass, Nanites, etc.) and 6 weapon classes (from SMGs to Railguns).
The Boss (The Bear): A massive central entity with 5,000 HP that challenges the agents' combat and evasion logic.
Real-time Neuro-Monitoring:
Live Synapse View: Visualizes positive (green) and negative (red) neural connections for the top-6 agents.
Activity Oscilloscope: A live wave-graph showing the motor-neuron output of the current leader.
AI "Thoughts": Textual interpretation of the AI's internal state (e.g., "Optimizing route...", "Target spotted!").
