# Private Msg

## Setup (both people)
1. Install Python 3.11 or 3.12 from python.org and tick "Add to PATH".
2. Unzip, then double-click `run.bat`. The first run needs internet to install one package.
Windows 10/11 needs the Microsoft Edge WebView2 Runtime (usually already installed).

## Connect
1. A presses **Create my code**, copies it and sends it to B.
2. B pastes it, presses **Connect**, and sends the reply code back.
3. A pastes the reply and presses **Connect**. Do this within a few minutes.

## Long distance
Works over the internet on many home networks. A public STUN server (Google) is used only to find your public address; messages and files never pass through it.
There is no relay, so some networks (mobile data, carrier-grade NAT, office firewalls) will fail. Then try another network, or install a VPN such as Tailscale on both laptops (a third-party service that needs an account).

## Privacy
- WebRTC encrypts everything (DTLS) with new keys each session. Anyone who can alter your codes in transit could impersonate your friend.
- Chat stays in memory. Incoming files are held in a temporary folder until you save or close, so the receiver needs free disk space (twice the file size to save on the same drive).
- The folder is deleted on exit, or on next launch after a crash. This is normal deletion, not forensic erasure. Windows paging and the WebView2 runtime can leave traces.

## Limits
One friend at a time, no automatic LAN discovery, no resume after a disconnect. Speed depends on your upload speed and WebRTC.

## Rebuild the zip
`python build.py`
