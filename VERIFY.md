# Verify

From the extracted folder, run:

~~~text
python Build_Docs.py --check
python -m unittest discover -s Tests
python Verify_Contents.py
~~~

These checks verify offline navigation, common privacy patterns and the payload file checksums. On Windows, `py -3` can substitute for `python`. Tests require Python 3.10 or newer. Browser viewing does not require Python. Setting `REPO_CLEAN_PRIVATE_TERMS` to an owner managed file outside the repository adds terms to the privacy scan. Never include that private terms file in a release.

To refresh docs, run `python Build_Docs.py --write`, then `python Verify_Contents.py --write`, and rerun all checks before committing. Run the official [Repo Clean Protocol](https://github.com/PurpleIndustriesAI/Repo_Clean_Protocol) scan over working tree and all reachable Git refs before public release. The archive checksum is separate from the file manifest.
