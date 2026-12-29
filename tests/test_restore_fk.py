from app.services.hosts_dump_sanitize import strip_hosts_copy_data_from_pg_dump
from app.services.pg_fk_prune import prune_pg_dump

DUMP = """COPY public.hosts (id) FROM stdin;
98
\\.
COPY public.admin_host_preferences (id, host_id) FROM stdin;
1\t98
2\t5
\\.
ALTER TABLE ONLY public.admin_host_preferences
    ADD CONSTRAINT fk_x FOREIGN KEY (host_id) REFERENCES public.hosts(id) ON DELETE CASCADE;
"""


def test_prune_and_defer(tmp_path):
    src = tmp_path / "a.sql"
    src.write_text(DUMP)
    assert prune_pg_dump(src, tmp_path / "b.sql") == {"admin_host_preferences.host_id": 1}
    assert "1\t98" in (tmp_path / "b.sql").read_text()
    assert strip_hosts_copy_data_from_pg_dump(tmp_path / "b.sql", tmp_path / "c.sql") == 1
    assert "CASCADE NOT VALID;" in (tmp_path / "c.sql").read_text()
