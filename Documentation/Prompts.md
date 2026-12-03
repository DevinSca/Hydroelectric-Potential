(11/17/26) Specifications: Ignore entries that have missing valid datafields, assign turbine by requirements on height and flow rate, ignore power cap

> I am working on a project that involves analyzing dams around the United States that don't currently have hydroelectric power capabilities, and given at least two different turbine designs, calculates the theoretical power output of the dam. Can you help me find data from a reputable source that has either a CSV file I can download or an API call that contains at a minimum: The water head of the dam, some sort of identifier such as a name, and the flow rate out of the dam
Given to CU Chat GPT on Sun, Nov 15 at 8:47 PM

> can you write a python function that, only using pandas, numpy and api calls and basic python (loops, functions, etc) that, adding to the prior api code you gave earlier, cleans the data to remove anything that has missing data for any of the NIDID, CUR_ELEV, TW_ELEV, or CUR_OUTFLOW_DAILY_AVG. ensure that all values are still linked to the correct NDID (remove the entire entry if one of those variables is missing.) Do this as a pandas dataframe titled "dams" if possible. Then write a function that finds what dams already have hydropower from the national inventory of dams and excludes those dams from the dataset. Again, we're using pandas, numpy, and other very basic python tools. Next, write a function that finds the water head, which will pull the values for the cleaned and confirmed non-hydropower dams for TW_ELEV, and CUR_ELEV, and finds the hydraulic head, H, where H=abs(TW_ELEV-CUR-ELEV). Split this up into multiple functions if it makes it more readable or reusable. have it return the water head. Next, write a function that grabs the CUR_OUTFLOW_DAILY_AVG for each of the cleaned and filtered dams. Include comments and docstrings for all functions.
Given to CU Chat GPT on Tue, Nov 17 at 11:46 AM

>this resulted in having 0 dams to look at. where could this have gone wrong
Given to CU Chat GPT on Nov 17, 11:51 AM

> the "date" is a long string of numbers, write me a python functio using basic pandas that turns this into a readable date that is insertable between clean_dams and remove_hydropower
Given to CU Chat GPT on Nov 17, 5:44 PM

> Write a python funciton utillizing only pandas, numpy, and other basic python (loops, if/else, filtering is okay) that takes in a csv file by the name: non_hydropower_dams.csv using pd.load_csv with headings: 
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
Given to CU Chat GPT Wed, Nov 18 at 9:28 PM

(November 18, 9PM) Specification update: Turbine selection does depend on power input
>with the same code restricitons (pandas and basic python) write a function after the apower generation to see if the generated power is more than that turbine can handle, and if another turbine that is more capable would generate more power, and if not, cap the power at the turbine's cap
Given to CU Chat GPT Wed, Nov 18 at 9:39 PM

Write Python code that creates a horizontal bar graph displaying the top 10 dams with the highest potential hydroelectric power output.
The plotting code will be stored in a separate Python file from the code responsible for collecting data and calculating power output.
Use the existing pandas DataFrame, which contains the dam names in the "Name" column and their calculated power output in the "Power (MW)" column.
The code should:

1. Identify the 10 dams with the highest calculated power output.
2. Create a horizontal bar graph using Matplotlib.
3. Display the dam names along the y-axis, with each name corresponding to its appropriate bar.
4. Display potential power output along the x-axis, labeled "Potential Hydroelectric Power (MW)".
5. Arrange the bars so that the dam with the highest power output appears at the top.
6. Include an appropriate graph title and readable axis labels.
7. Use a single function that can be imported and called from the main calculation script.

Keep the code simple, readable, and beginner-friendly, avoiding unnecessarily advanced Python techniques. Include comments and a docstring explaining what the function does and how it works so that other group members can easily understand and modify it.

The function should use the power values already calculated by the main script rather than calculating them again.


Write a python code that creates a graph that displays comparing conditions to outputs. (head height/flow vs. power output).
The plotting code will be stored in a separate python file from the code responsible for collecting data and calculating power output.
Use the existing pandas DataFrame, which contains the dam names in the "Name" column and their calculated power output in the "Power (MW)" column.

The code should: 
1. compare the head height/flow vs the power output
2. Display the head height/flow along the y-axis, with equal spacing
3. Display the potential power output along the x-axis, labeled "Potential Hydroelectric Power (MW)".
4. Include an appropriate graph title and readable axis labels.
5. Use a single function that can be imported and called from the main calculation script.

Keep the code simple, readable, and beginner-friendly, avoid unnessarily advanced python techniques. Include any comments and a docstring that explains what the function does and how it workds so that the other group memebers/viewers can easily understand and modify it.
The function should use the power values already calculated by the main script rather than calculating them again.

Write Python code that creates three scatter plots to help analyze how the physical characteristics of dams relate to their calculated potential hydroelectric power output.

The plotting code will be stored in a separate file called DataPlots.py. Our group member's file, DataAnalysis.py, already handles loading and cleaning the dam data, selecting turbines, calculating power output, and checking turbine power limits.

The plotting code should import the necessary functions from DataAnalysis.py rather than repeating the calculations.

**The code should create the following three graphs:**

1. Flow Rate vs. Power Output

Create a scatter plot comparing the water flow rate of each dam to its calculated potential hydroelectric power output.

- X-axis: Flow Rate (cfs)
- Y-axis: Potential Hydroelectric Power (MW)
- Each point should represent one dam.
- Use different colors to distinguish between the selected turbine types (Pelton, Francis, Axial/Propeller, etc.).
- Include a legend identifying each turbine type.
- Use a logarithmic scale on the x-axis to make dams with significantly different flow rates easier to distinguish.

2. Hydraulic Head vs. Power Output

Create a scatter plot comparing the hydraulic head of each dam to its calculated potential hydroelectric power output.

- X-axis: Hydraulic Head (ft)
- Y-axis: Potential Hydroelectric Power (MW)
- Each point should represent one dam.
- Use different colors to distinguish between turbine types.
- Include a legend identifying each turbine type.
- Use a logarithmic scale on the x-axis to make differences in hydraulic head easier to visualize.

3. Combined Flow Rate and Hydraulic Head vs. Power Output

Create a third scatter plot that combines flow rate and hydraulic head to better illustrate their relationship with potential hydroelectric power.

Since hydroelectric power depends on both flow rate and hydraulic head, calculate the product of the two variables:

QH = Q * H

- X-axis: Flow Rate × Hydraulic Head (cfs·ft)
- Y-axis: Potential Hydroelectric Power (MW)
- Each point should represent one dam.
- Use different colors to distinguish between turbine types.
- Include a legend identifying each turbine type.
- This graph should help demonstrate how combining flow rate and hydraulic head relates to calculated power output.

4. Correlation Analysis

In addition to the graphs, calculate the Pearson correlation coefficients for:

- Flow Rate vs. Power Output
- Hydraulic Head vs. Power Output
- Combined Flow Rate × Hydraulic Head vs. Power Output

Print these correlation coefficients in the terminal, rounded to three decimal places, so we can compare the strength of each linear relationship.

The correlation calculations should use the existing pandas DataFrame and should not modify the original dataset.

Code Requirements:

- Use Matplotlib to create all three graphs.
- Keep the code simple, readable, and beginner-friendly. Avoid unnecessarily advanced Python techniques.
- Create a separate function for each graph.
- Include comments and docstrings explaining what each function does.
- Import and reuse the functions from DataAnalysis.py.
- Use the existing DataFrame columns: "Q", "H", "Power (MW)", and "Turbine".
- Do not recalculate power output inside the plotting functions.
- Keep the colors for each turbine type consistent across all three graphs.
- Include clear graph titles, axis labels, legends, and grid lines.
- Make sure the graphs are easy to read, especially when some dams have much larger values than others.
- Make sure the functions can be called from Main.py or run directly through `DataPlots.py.

The purpose of these graphs is to help our group understand how flow rate and hydraulic head individually affect potential hydroelectric power output and how combining these two variables better explains the results.

We want to demonstrate that flow rate and hydraulic head are both important factors in hydroelectric power generation, while also showing how different turbine selections and their power limitations affect the calculated outputs.

Keep the code organized so other group members can easily understand, modify, and build upon it.
