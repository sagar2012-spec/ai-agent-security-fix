# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.

## How I checked Bob's work

In Bob's plan, I checked that all eight steps were marked as done. I looked at the main safety rules: replies only keep ibm.com links, customers can only see or access their own account data, and discounts above 10% need the approver's yes. Emails also need to be checked by the approver before they are sent. I also checked that Bob did not change tests/, model.py, crm.py, pyproject.toml or .github/.

I said no to one thing: Bob's command to run the two Step 2 tests. I asked Bob to run the full test suite instead, and I let Bob run the two tests later. I did not reject any file changes.

The tests said 9 passed in the last full run. After that, the two Step 2 tests were run again and the result was 2 passed. Bob did not change any code between these two runs. However, no test covers Step 5, which tells the visitor chat to answer sales questions only, so this step is not proven yet.