## MODIFIED Requirements

### Requirement: Short URL expansion

`index.html` SHALL expand `?shorturl=<code>` through the Google Apps Script endpoint and go to the returned address. If the lookup fails or returns nothing, it SHALL log the failure and show the landing page without a script error.

#### Scenario: Short URL
- **WHEN** `/?shorturl=abc` is opened and the script returns a long URL
- **THEN** the browser goes to that URL

#### Scenario: Short URL lookup fails
- **WHEN** `/?shorturl=abc` is opened and the script responds with an error status
- **THEN** the failure is logged with its HTTP status, no ReferenceError is thrown, and the landing page is shown
