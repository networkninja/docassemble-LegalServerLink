# Setting up LegalServer and Docassemble together

This outline is for someone who uses Docassemble and is coordinating a new
LegalServer connection. You do not need to do every technical step yourself.
Use the checklist to work with your LegalServer administrator, Docassemble server
administrator, and interview developer; one person may fill more than one role.

## What the connection does

From a LegalServer case, staff can start a Docassemble interview. LegalServer
passes information identifying the site, case, and launching user to Docassemble;
the interview can then request the case information it needs. It can also be
programmed to save completed documents back to that case.

**Installing the connector does not automatically convert your interviews.**
Each existing interview repository (the place where its files are maintained)
needs changes and testing before that interview can use the integration.
LegalServer does not provide a screen to map individual fields into Docassemble:
the interview must request and use the needed data itself.

## Before you start

- [ ] Pick one interview and a test case for a pilot. Agree on which LegalServer
  fields it needs, which documents it should produce, and whether files should
  be saved back. Use non-sensitive test data where possible.
- [ ] Identify the LegalServer administrator, Docassemble server administrator,
  interview developer, and the staff who will test the workflow.
- [ ] Confirm you can configure your organization's own Docassemble server.
  This package requires Docassemble **1.4.54 or later**. For 1.4.53 or earlier,
  the server container must be upgraded; an upgrade in Package Management alone
  is not enough. Have the server administrator assess the upgrade.
- [ ] Ask [LegalServer support](mailto:support@legalserver.org) to enable the
  Docassemble Integration module and LegalServer API v2. LegalServer's help
  article lists a price of **$2,500 plus $50/month**; confirm current pricing and
  any change order with LegalServer. This package's README says premium APIs are
  not required.
- [ ] Decide who may use each interview and whether anyone outside staff needs
  access. Agree on a security review before using real client data.

## 1. Give Docassemble access to LegalServer

**LegalServer administrator, with the Docassemble administrator**

1. Create a dedicated LegalServer API account and user role. Give it the API
   permissions needed for the planned interviews and access to the intended
   cases. The [README's API permissions list](https://github.com/networkninja/docassemble-LegalServerLink/blob/main/README.md#legalserver-api-configuration)
   provides the package's baseline and optional permissions; add optional access
   only as needed. In particular, review `API Access all Cases` carefully rather
   than granting it automatically.
2. Create a LegalServer personal access (bearer) token using the
   [Manage Personal Access Tokens Block](https://help.legalserver.org/article/2469-manage-personal-access-tokens-block).
   Arrange separate credentials for demo and live sites as applicable. Record
   each token's actual expiration date and plan to renew it; the README says
   these tokens expire one year after creation.
3. Give the token and expiration date to the Docassemble administrator through
   an approved secure channel. This token goes **in Docassemble's server
   configuration** and allows Docassemble to call LegalServer. It is not the
   Docassemble API key described below.

## 2. Install and configure the connector in Docassemble

**Docassemble server administrator**

1. In Docassemble's **Package Management**, install this package from
   `https://github.com/networkninja/docassemble-LegalServerLink`. Select the
   appropriate branch and click **Update**. Installation restarts the server;
   coordinate that with users. See [Docassemble's installation instructions](https://docassemble.org/docs/packages.html#github_install).
2. In **User List → Edit Privileges**, add the Docassemble role `legalserver`.
   Assign it to the account whose Docassemble API key LegalServer will use.
   Create that key from the account's profile under **API keys**. Confirm the
   key and account have the access needed for the integration, and restrict
   them appropriately. See [Docassemble API keys](https://docassemble.org/docs/api.html#api%20key).
3. In Docassemble's server **Configuration**, add a `legalserver` section with
   the LegalServer token and expiration for each site, plus the list of
   interviews to offer. The following is a *shape example*, not working
   credentials; replace the placeholders and use the actual expiration date:

   ```yaml
   legalserver:
     mysite-demo:
       bearer: YOUR_LEGALSERVER_DEMO_TOKEN
       expiration: 2030-12-31
     interviews:
       - interview: docassemble.YourPackage:data/questions/your_interview.yml
         name: Your interview name
         external: False
         sites:
           - mysite
   ```

   Use lowercase site keys. For example, the package derives `mysite` for the
   live site and `mysite-demo` for its demo site. The `interview` is the path to
   the installed interview file, not a web link; `name` is its display name.
   `external` defaults to `False`. The optional `sites` list limits which
   LegalServer site abbreviations are offered the interview; an omitted or empty
   list makes it available to all connected sites. The credential key for a demo
   site has `-demo` appended; confirm the interview's site identifiers and
   demo/live availability against your LegalServer setup. See the
   [full configuration examples](https://github.com/networkninja/docassemble-LegalServerLink/blob/main/README.md#docassemble-configuration).
4. The package provides the authenticated `/lsinterviews` endpoint, which returns
   the configured interview list. After installation and configuration, have
   the administrator verify that the endpoint is reachable from LegalServer and
   accepts the intended Docassemble API key. A 403 can indicate a key or role
   problem. Never place real keys in a repository, email, or shared document.

## 3. Update each interview repository

**Docassemble interview developer, with the interview owner**

For every interview you want to connect:

1. Update the interview's repository/package to depend on `docassemble.LegalServerLink`
   as appropriate for its packaging and deployment process, and ensure that
   both packages are installed on the target Docassemble server. Use a version
   your team has tested. The connector repository supplies reusable code; you
   normally adapt your own interview repository rather than copying its code or
   modifying this connector for each interview.
2. Include the connector's `LSLink.yml` in the interview:

   ```yaml
   include:
     - docassemble.LegalServerLink:data/questions/LSLink.yml
   ```

3. Update the interview logic to collect the initial LegalServer launch data
   (`collect_initial_legalserver_data`) and call the relevant `parse_...`
   blocks for the fields the interview needs. Map those values to the
   interview's questions, calculations, and document templates; handle missing
   information and errors. Only request data necessary for the job. The
   [sample letter](https://github.com/networkninja/docassemble-LegalServerLink/blob/main/docassemble/LegalServerLink/data/questions/sample_letter.yml)
   demonstrates an alternative sequence using the individual initialization
   blocks, and the [README's usage section](https://github.com/networkninja/docassemble-LegalServerLink/blob/main/README.md#using-this-package) lists
   the available objects and parsing blocks.
4. Add access controls. LegalServer recommends requiring login or limiting
   privileges for interviews using this package. Review who can start the
   interview and what case data the shared API account can access. Include a
   separate security design for any client-facing interview; marking it
   `external` only changes how LegalServer displays the link and **does not
   itself authorize or protect the interview**.
5. If documents should return to LegalServer, add and test a call to
   `post_file_to_legalserver_documents_webhook`. A single file is saved to the
   case; a ZIP is unpacked and linked to a case note, according to the
   [function documentation](https://github.com/networkninja/docassemble-LegalServerLink/blob/main/Functions.md#post_file_to_legalserver_documents_webhook).
   Confirm success or show a useful error rather than assuming every upload worked.
6. Review and commit the changes without credentials or client data. Build,
   release, and install the updated interview package in the test environment;
   then add its installed package path to the Docassemble interview list above.
   Repeat for each repository and interview to be connected. If the organization
   maintains its interviews in the Playground, update and release the
   corresponding package rather than relying on a temporary Playground version.

## 4. Connect and enable the interview in LegalServer

**LegalServer administrator**

1. Give appropriate user roles permission to configure interviews and to
   generate them. The [LegalServer help article](https://help.legalserver.org/article/2754-docassemble-integration)
   calls these `Edit Docassemble Templates` and `Generate Docassemble Templates`;
   this repository's README calls them `Edit Docassemble Interviews` and
   `Generate Docassemble Interviews`. Check the labels on your site and ask
   LegalServer support if they are unclear.
2. Go to **Admin → Docassemble Settings**. Enter the Docassemble server URL and
   the **Docassemble API key** created in step 2, and save. This is the reverse
   direction from the LegalServer bearer token stored in Docassemble.
3. Refresh the available interviews using the refresh icon at the top of the
   list. New interviews appear inactive. Open the pilot interview, set its title,
   activate it, and, if needed, limit it by problem code, office, program, or
   other available criteria. Confirm that the intended test case matches.

## 5. Test the whole trip before going live

**Interview owner, developer, and administrators**

- [ ] On the test case, find the **Docassemble Interviews** list and select
  **Launch the Docassemble Interview**. Follow the link in the popup. LegalServer
  includes a reset parameter so the launch starts a new interview session.
- [ ] Confirm the correct interview opens, the expected test-case data appears,
  missing data is handled, and the output is correct. Check that users without
  permission cannot launch or access it.
- [ ] If saving files back, verify the correct files appear on the correct case,
  and check the case note for ZIP uploads. Test the failure message as well.
- [ ] If an interview is configured as external, confirm the popup provides a
  link to copy rather than a clickable link. Test the approved recipient's
  access and privacy safeguards before sharing; treat the link as sensitive.
- [ ] Resolve failures, approve the pilot, then repeat the necessary configuration,
  release, and checks for the live site. Train staff on launching interviews,
  finding returned documents, and reporting problems.

## Troubleshooting and ongoing care

| Symptom | First things to check |
| --- | --- |
| Interview does not appear | Is its package installed and path correct? Is it in the Docassemble `interviews` list for this site? Refresh in LegalServer, activate it, and check case filters and user permissions. |
| Refresh fails or returns 403 | Check server URL and connectivity, connector installation, Docassemble API key, and the key owner's `legalserver` role. |
| Interview opens but case data fails | Check that API v2 is enabled, the correct lower-case site key, LegalServer token and expiration, API account permissions, and case access are configured. |
| Information or output is missing | Check the interview's initialization, parsing blocks, field mapping, missing-data handling, and document templates. |
| Document does not return | Check the interview's upload call, token and relevant permissions, and upload error; verify the target case and folder. |

Assign owners to renew LegalServer tokens before they expire, review permissions
and external access, and test connector/interview updates in demo before release.
When an interview is added or changed, deploy its package, update the configured
list if necessary, and refresh LegalServer's list.

## More detail

- [LegalServer's Docassemble Integration help article](https://help.legalserver.org/article/2754-docassemble-integration)
- [Connector README](https://github.com/networkninja/docassemble-LegalServerLink/blob/main/README.md) and [function reference](https://github.com/networkninja/docassemble-LegalServerLink/blob/main/Functions.md)
- [Docassemble package management](https://docassemble.org/docs/packages.html)
- [LegalServer support](mailto:support@legalserver.org)
