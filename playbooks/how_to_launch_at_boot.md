# How to launch the agent at boot

Method: `systemd`

It is possible to use a tmux plugin called
[tmux-continuum](https://github.com/tmux-plugins/tmux-continuum)
to launch something at boot.

Here I propose to use systemd, scoped to the user (no sudo required).

## Method systemd

The file to write:

```systemd
# ~/.config/systemd/user/tmux-pi.service
[Unit]
Description=Launch the agent at boot

[Service]
Type=forking
ExecStart=/usr/bin/tmux new -d pi
ExecStop=/usr/bin/tmux kill-server

[Install]
WantedBy=default.target
```

Then do something like this:

```bash
systemctl --user daemon-reload
systemctl --user enable tmux-pi.service
systemctl --user status tmux-pi.service

# Start the user service manager at boot,
# and even keep it when the user logs out.
loginctl enable-linger $USER
```

Then do `tmux a` to attach.

### EOF
