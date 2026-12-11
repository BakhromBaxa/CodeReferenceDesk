# Live demonstration · Code Reference Desk

Extract the **portable Windows x64 ZIP** and double-click **Start Demo.cmd**. The launcher opens the app in your browser and prints its local address. Leave the console open during the presentation. In the source edition, complete the README setup first.

## Three-minute presentation

1. **Show the collection (30 seconds).** Point to the home page totals, then select Python under **Language collections**. The collection has 177 documents, including 68 on pandas. Explain that the offline process extracted and indexed those documents before the question arrived.
2. **Ask and inspect (60 seconds).** Choose **What is pandas?**, click **Ask question**, and expand **Retrieved passages**. Compare the definition with the official pandas overview. Choose **Read a CSV** to see how the desk retrieves a specific API, then look for `pandas.read_csv` in the evidence.
3. **Switch languages (45 seconds).** Select Java, choose **ArrayList elements**, and submit it. The class description permits null elements. Open the excerpt and find that statement. The earlier Python answer retains its language label in the conversation.
4. **Invite a question (45 seconds).** Pick a collection and accept a question from the audience. If the answer seems incomplete, inspect the retrieved text and explain whether the gap comes from the corpus, ranking, or generation.

## Questions from the six-language live run

| Select | Ask | What to look for in the evidence |
| --- | --- | --- |
| Python | What is pandas? | The pandas documentation describes a Python library for working with and analyzing labeled data. |
| C++ | What does vector::capacity return? | The number of elements that fit in the vector’s allocated storage before it needs to allocate more. |
| C# | What is the default value of a nullable value type? | The default represents null and HasValue is false. |
| Java | Does ArrayList permit null elements? | OpenJDK’s class-level comment explicitly permits all elements, including null. |
| JavaScript | What does Array.prototype.map return? | A new array containing the callback results. |
| TypeScript | What does the keyof operator produce for an object type? | The handbook describes a string or numeric literal union of its keys. |

The shipped application produced answers consistent with these excerpts in the demonstration. Results on new questions depend on coverage and retrieval. To run these six questions again, keep the app open and run the following from the extracted portable folder. Match the port to the one shown in the launcher.

```bat
runtime\python.exe demo.py --base-url http://127.0.0.1:8765
```

To demonstrate offline ingestion, close the app, run `runtime\python.exe ingest.py`, and relaunch. The included collection should produce 455 documents and 17,118 passages. To stop the app and its model server, press Ctrl+C in the launcher.
