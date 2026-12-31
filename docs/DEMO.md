# How to show SpaceRAG in an interview

## Get ready first

1. Close heavy programs such as games or many browser tabs.
2. Double-click **SpaceRAG.bat** and wait for the app to open.
3. Ask one question before the interview starts. The first answer is the slowest.
4. Try every question below once, so there are no surprises.

If you cannot run the app, show the [online version](https://spacerag-project.vercel.app). Say clearly that it shows saved answers and does not run the AI model.

## A short demo, step by step

**1. Explain the problem.** A chatbot can make up facts. SpaceRAG answers only from its documents and shows you the page.

**2. Ask for a fact.**

> On what date did the InSight lander touch down on Mars?

Point at the document name and page number under the answer. Open **Read the evidence**, then turn on **Show the original page**.

**3. Compare NASA and ISRO.**

> Compare the mass of NASA's Ingenuity helicopter with the mass of ISRO's Chandrayaan-3 rover.

Show that the answer uses a source from each agency.

**4. Ask something the documents cannot answer.**

> What was the total cost of the Apollo 11 mission?

The app should say that the information was not found. Explain that this is on purpose.

**5. Add your own PDF.** Open the **Library** tab, upload a small PDF, ask one question about it, then remove it.

**6. Be open about weak spots.** Open the **Scorecard** tab, tick **Show only failures** and explain one of them.

## Questions you may get

**Why did you not use LangChain?**
To show how each step works: reading the PDF, splitting the text, searching and checking the answer.

**Why NumPy and not a vector database?**
There are only about 1,300 pieces of text. NumPy can compare them all quickly, so a database is not needed yet.

**How do you stop made-up answers?**
If no piece of text is close enough to the question, the app does not answer. The model is told to say when it cannot answer. Then the app checks the sources, the numbers and the words in the answer.

**Does that stop every wrong answer?**
No. It lowers the number of mistakes. A wrong fact can still pass, so it is worth reading the page.

**What would you improve next?**
A larger model, reading text from picture pages, adding keyword search and reading tables better.
