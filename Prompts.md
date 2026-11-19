Write a python funciton utillizing only pandas, numpy, and other basic python (loops, if/else, filtering is okay) that takes in a csv file by the name: non_hydropower_dams.csv using pd.load_csv with headings: 
OBJECTID,	NIDID,	PUBLIC_NAME,	LOCATION_KIND_ID,	CUR_ELEV,	TW_ELEV,	CUR_OUTFLOW,	UNIT_ID_ELEV,	UNIT_ID_FLOW, ELEV_DATE,	TW_ELEV_DATE,	OUTFLOW_DATE,	PURPOSES,	H,	Q, and creates a dataframe called dams from this data. 
Filter the dataframe it so that we only have the NIDID, Name, Q, and H. Q is in cfs, H is in ft. include a simple docstring for this and all future functions, and comment for each chunk of code.

Next, write a function that finds the best dam given the data to find the turbine of the highest efficency that works for the given constraints and adds both the name of the turbine and the turbine efficency to the dataframe as seperate columns
Axial/Propeller turbine:Max flow 1,000,000 cfs,max head: 220 ft,max output: 200,000 KW,avg max efficiency: 94%
Francis Turbine:Max Flow: 1,000,000 cfs,max head: 15,000 ft,max output: 750,000 KW,min operating efficiency: 60%,avg max efficiency: 90%
Pelton turbine:Max flow: 1765 cfs,Max Head: 5905 ft,max output 435,000 KW,avg max efficiency: 97%

Next, write a function that finds the power output for the given Q, H, efficency from the turbine from P_t=pgH_nQn_t 
where P_t is the turbine generated power in watts, p = rho (density of water in english customary units), g = gravity in english units,
H_n is the head (H in our dataframe), Q is the flow rate, synomomous with the Q from our dataframe, and n_t is the efficency from the turbine.

Next, Find the three dams that generated the most power, and give the name, height, flow rate, turbine, and power generated.
