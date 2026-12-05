# Team Contributions

This record describes each member's implementation responsibilities in the Video Game Sales project, as confirmed by the team.

| Team member | Area | Contribution |
| --- | --- | --- |
| أحمد طريش | Data cleaning | Implemented the pandas cleaning workflow: inspected the original dataset, checked missing values and duplicate records, applied the documented cleaning decisions, and exported the cleaned dataset used by the analysis and visualization stages. Documented the changes and their effect on the data. |
| منصور الهمام | Data analysis | Implemented the analysis component using pandas and NumPy. Organized the analysis through the base class and its subclasses, calculated grouped totals and averages, and produced regional comparisons and summary tables addressing the project's research questions. |
| مهند الخنين | Data visualization | Implemented the visualization component using Matplotlib and Seaborn. Created the sales histogram, genre total-and-average comparison, regional heatmap, and regional-winner chart. Refined titles, labels, units, colors, and display ranges, and explained how the figures relate to the research questions. |

## How the components work together

The cleaning stage supplies a shared cleaned dataset. The analysis stage calculates the summaries, and the visualization stage uses the cleaned data and analysis results to present the findings. This organization keeps each member's implementation role clear while connecting the three stages into one project.
## Reviewed work
Each team member reviewed their own implemented component, as confirmed by the team.
| Team member | Reviewed work |
| --- | --- |
| أحمد طريش | Reviewed his data-cleaning code, cleaning decisions, cleaned dataset, and cleaning documentation. |
| منصور الهمام | Reviewed his data-analysis code, pandas and NumPy calculations, regional comparisons, and summary results. |
| مهند الخنين | Reviewed his visualization code, the four figures, their labels and units, and the explanations of the findings. |
