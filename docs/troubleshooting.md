# Troubleshooting

## Old COPR causes 404 during rebase

The old vietsman patched-kernel repository no longer exists. If it's still configured, rebasing fails with a 404. Disable it:

```bash
sudo mkdir -p /etc/yum.repos.d.disabled
sudo mv /etc/yum.repos.d/*vietsman*patched-kernel-bc250*.repo /etc/yum.repos.d.disabled/ 2>/dev/null || true
```

## Sunshine crashes

First reinstall the Bazzite integration:

```bash
ujust setup-sunshine
```

If Sunshine crashes with `status=139`/SIGSEGV, test software encoding:

```bash
systemctl --user stop homebrew.sunshine.service
mkdir -p ~/.config/sunshine
sed -i '/^encoder *=/d;/^capture *=/d' ~/.config/sunshine/sunshine.conf 2>/dev/null || true
printf '\nencoder = software\ncapture = kms\n' >> ~/.config/sunshine/sunshine.conf
systemctl --user restart homebrew.sunshine.service
journalctl --user -u homebrew.sunshine.service -b -f
```

Then open `https://localhost:47990` or `https://<host-ip>:47990`.

See the [Bazzite Sunshine documentation](https://docs.bazzite.gg/Advanced/sunshine/) for more.

## More help

The [AMD BC-250 guide](https://elektricm.github.io/amd-bc250-docs/) covers BIOS, hardware and other distributions. If an image fix itself misbehaves, check [included fixes](fixes.md) for how to check or change it.
