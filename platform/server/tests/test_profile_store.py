

def test_reduce_motion_is_a_plain_switch():
    """UX8 «Λιγότερη κίνηση»: off by default, only a real bool turns it on (rule 6: motion can be turned off)."""
    from unibridge import profile_store as P
    assert P.clean({})["reduce_motion"] is False
    assert P.clean({"reduce_motion": True})["reduce_motion"] is True
    assert P.clean({"reduce_motion": "yes"})["reduce_motion"] is False
    assert P.merge(P.clean({}), {"reduce_motion": True})["reduce_motion"] is True


def test_sign_avatar_only_signflow_vrm_paths():
    from unibridge.profile_store import _avatar
    assert _avatar("/avatars/default.vrm") == "/avatars/default.vrm"
    assert _avatar("/avatars/user/maria-1a2b3c4d5e.vrm") == "/avatars/user/maria-1a2b3c4d5e.vrm"
    assert _avatar("none") == "none"
    for bad in ("/avatars/../secret.vrm", "https://evil.example/x.vrm", "/avatars/user/x.glb", 5, None, "javascript:alert(1)"):
        assert _avatar(bad) == ""
