#!/usr/bin/env python3
#
# SPDX-FileCopyrightText: 2026 aerynOS Developers
#
# SPDX-License-Identifier: MPL-2.0
#
"""Force GitKraken to treat every repository as public.

GitKraken probes the remotes of the current repository to decide whether it is
private: `determineIfRepositoryIsPublic` gates the private-repository modal on
open, and `determineDiscoverabilityOfExistingRemote` rejects pushes to private
repositories. Both sagas are patched to return a fixed result.

The replacements are exactly the same length as the original text, so the
offsets stored in the asar header stay valid and no repack is needed.
"""

import os
import stat
import sys

PATCHES = [
    (
        b"function*determineIfRepositoryIsPublicSaga(We){"
        b"const Ve=yield(0,un.select)(Nn.getRepoPath);",
        b"function*determineIfRepositoryIsPublicSaga(We){return!0;",
    ),
    (
        b"function*determineDiscoverabilityOfExistingRemoteSaga(Ve){"
        b"yield(0,un.call)(tryWaitForInitialPhoneHomeAndCheckRemotesForLocality);",
        b"function*determineDiscoverabilityOfExistingRemoteSaga(Ve){return!1;",
    ),
]


def main(path):
    with open(path, "rb") as f:
        data = f.read()

    for old, new in PATCHES:
        if data.count(new) == 1:
            continue
        count = data.count(old)
        if count != 1:
            raise SystemExit(
                f"{path}: expected 1 occurrence of {old[:60]!r}, found {count}"
            )
        data = data.replace(old, new + b" " * (len(old) - len(new)))

    os.chmod(path, os.stat(path).st_mode | stat.S_IWUSR)
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main(sys.argv[1])
