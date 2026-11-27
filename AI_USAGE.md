# AI usage

## Tools I used, and for what

I used ChatGPT to help translate the specification into implementation plans, draft the PSI calculations, Egyptian PII validation and redaction logic, and the FastAPI prediction service. I used the supplied template and public tests as the local contract, and reviewed the edge cases against the task requirements.

## The PII cases my AI-written regex missed at first, and how I found them

The first phone-pattern draft needed stricter boundary handling for country prefixes and long digit runs, and the first ID check needed real calendar-date validation rather than checking only the month range. I caught these by comparing counter-examples against the specification: Arabic-Indic and Persian digits, mixed scripts, separators, invalid leap dates, unknown governorate codes, and extra digits on either side. I then kept offsets against the original string by translating digits without changing string length.

## One sentence on what my service does when the model is down, written for a pharmacist

If the prediction model is unavailable or gives an unusable result, the service still gives you a clearly labelled rule-based shortage-risk estimate and redacts patient identifiers from the note.
