Power Query instructions

1. Open Excel -> Data -> Get Data -> From File -> From Folder.
2. Point to folder: `D:\PROJECTS\AAB` and click OK.
3. In the Power Query preview, click "Transform Data".
4. In the Advanced Editor, replace the query with the contents of `PowerQuery_M.txt` (paste entire file) and click Done.
5. If Excel prompts about privacy settings, set to "Ignore privacy levels" for local processing.
6. Refresh the query — it will read all `.xls`/`.xlsx` files in the year folders and produce a table.
7. Load the `Final` query into a table named `AllTransactions` on a new worksheet.
8. Create PivotTables from `AllTransactions` for Monthly totals, Top vendors, and Balance trend.
9. To update vendor mapping: create a new Excel table `VendorMapping` with columns `Pattern,Vendor,Category,MatchType,FuzzyThreshold` and use `Merge Queries` for matching.

Notes:
- If a file's sheet name differs, the query falls back to the first sheet; to force another sheet edit the `Sheets` filter.
- Company account used to infer direction: `20208000105280634001`.
