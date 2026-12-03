# Hydroelectric-Potential
### Abstract
We intend to analyze the hydroelectric potential of dams in the United States that don't already have hydroelectric infrastructure. Given the specifics of the dam, we will choose the most appropriate turbine, and calculate the maximum power generation capability of the dam.

### Process
We will be taking an inventory of dams from an API call from ArcGIS and cross-referencing the NIDIDs of each individual to remove any instances of dams that already are retrofitted with hydropower capabilities. We will also neglect dams that are missing required information to calculate the power generation (pool height, tailwater height, or flow rate)

We then aim to determine the best turbine given the requirements we researched on head, flow, and efficiency limits for each design. After determining the appropriate turbine, the potential power generation will be calculated. We will compare the power generation capabilities of all entries we analyzed, and select the top 3 dams that would generate the most power and consequently, benefit the most from a hydroelectric installation.

## How It Works:
In order to use this project, python, pandas, numpy, and matplot must be installed. If not using the given csv files, Run PullCleanData.py first, then DataAnalysis.py, then either DataPlots.py or DataPlotComparingConditions.py. This project creates two CSV files, one for the dams to analyze, and one for the completed result. 

## Research for Turbine Data
### Axial/Propeller turbine:

- Max flow 1,000,000 cfs
- max head: 220 ft
- max output: 200,000 KW
- avg max efficiency: 94%

### Francis Turbine: 

- Max Flow: 1,000,000 cfs
- max head: 15,000 ft
- max output: 750,000 KW
- min operating efficiency: 60%
- avg max efficiency: 90%


### Pelton turbine
- Max flow: 1765 cfs
- Max Head: 5905 ft
- max output 435,000 KW
- avg max efficiency: 97%

<img width="1142" height="478" alt="image" src="https://github.com/user-attachments/assets/2e019b43-e7e0-432f-9e70-66b532b37637" />

## Power Generation:

The output power of a turbine is calculated as:
$P_t=p*g*H_n*Q*n_t [watts]$

- Pt=Power generated in turbine shaft 
- p=Water density (1000 kg/m^3) 
- Hn= Net Head 
- Q=Water flow rate 
- G=Gravity acceleration constant 
- nt=Efficiency 

## Sources

- https://www.researchgate.net/publication/387968494_DESIGN_AND_ANALYSIS_OF_HYDRO_TURBINES_FOR_ELECTRICAL_POWER_GENERATION
- https://www.sciencedirect.com/topics/engineering/francis-turbines
- https://www.sciencedirect.com/science/article/pii/S2090447921004627
- https://www.sciencedirect.com/science/article/pii/S1270963826016676
