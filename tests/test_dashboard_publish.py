import unittest
from unittest import mock

from scripts import dashboard_publish


class DashboardPublishTests(unittest.TestCase):
    def test_resolve_publish_commit_message_prefers_explicit_message(self) -> None:
        actual = dashboard_publish.resolve_publish_commit_message(
            business_date="2026-05-11",
            mode="interactive",
            explicit_message="Manual override",
        )

        self.assertEqual(actual, "Manual override")

    def test_publish_dashboard_returns_no_changes_when_publish_scope_is_clean(self) -> None:
        with mock.patch("scripts.dashboard_publish._ensure_git_available"), mock.patch(
            "scripts.dashboard_publish._check_staged_files"
        ), mock.patch(
            "scripts.dashboard_publish._run_git",
            side_effect=[
                dashboard_publish.CommandResult(0, "D:/WorkCode/AI_Digest\n"),
                dashboard_publish.CommandResult(0, "main\n"),
                dashboard_publish.CommandResult(0, "git@github.com:Django604/AI_Digest.git\n"),
                dashboard_publish.CommandResult(0, ""),
                dashboard_publish.CommandResult(0, ""),
            ],
        ):
            actual = dashboard_publish.publish_dashboard(
                skip_rebuild=True,
                log=lambda _message: None,
            )

        self.assertEqual(actual["publishStatus"], "no_changes")
        self.assertEqual(actual["publishRemote"], "origin")
        self.assertEqual(actual["publishBranch"], "main")
        self.assertEqual(actual["publishTarget"], "github_pages_and_cloudflare_pages")
        self.assertEqual(actual["publishPagesUrl"], dashboard_publish.PAGES_URL)
        self.assertEqual(actual["publishCloudflarePagesUrl"], dashboard_publish.CLOUDFLARE_PAGES_URL)

    def test_publish_dashboard_retries_interrupted_push_once(self) -> None:
        logs: list[str] = []
        with mock.patch("scripts.dashboard_publish._ensure_git_available"), mock.patch(
            "scripts.dashboard_publish._check_staged_files"
        ), mock.patch(
            "scripts.dashboard_publish._run_git",
            side_effect=[
                dashboard_publish.CommandResult(0, "D:/WorkCode/AI_Digest\n"),
                dashboard_publish.CommandResult(0, "main\n"),
                dashboard_publish.CommandResult(0, "git@github.com:Django604/AI_Digest.git\n"),
                dashboard_publish.CommandResult(0, ""),
                dashboard_publish.CommandResult(0, "docs/data/dashboard.json\n"),
                dashboard_publish.CommandResult(0, "[main abc1234] Auto publish dashboard data 2026-05-11 (interactive)\n"),
                dashboard_publish.CommandResult(0, "a" * 40 + "\n"),
            ],
        ), mock.patch(
            "scripts.dashboard_publish._run_command_with_timeout",
            side_effect=[
                dashboard_publish.CommandResult(3221225786, ""),
                dashboard_publish.CommandResult(0, "To github.com:Django604/AI_Digest.git\n   old..new  HEAD -> main\n"),
            ],
        ) as run_command_mock, mock.patch("scripts.dashboard_publish.time.sleep") as sleep_mock:
            actual = dashboard_publish.publish_dashboard(
                business_date="2026-05-11",
                mode="interactive",
                skip_rebuild=True,
                log=logs.append,
            )

        self.assertEqual(actual["publishStatus"], "success")
        self.assertEqual(actual["publishCommitSha"], "a" * 40)
        self.assertEqual(actual["deploymentStatus"], "pending")
        self.assertEqual(actual["publishTarget"], "github_pages_and_cloudflare_pages")
        self.assertEqual(actual["publishPagesUrl"], dashboard_publish.PAGES_URL)
        self.assertEqual(actual["publishCloudflarePagesUrl"], dashboard_publish.CLOUDFLARE_PAGES_URL)
        self.assertEqual(run_command_mock.call_count, 2)
        sleep_mock.assert_called_once_with(2)
        self.assertTrue(any("Push was interrupted once; retrying after a short pause..." in line for line in logs))

    def test_publish_dashboard_pushes_existing_commits_when_publish_scope_is_clean(self) -> None:
        logs: list[str] = []
        with mock.patch("scripts.dashboard_publish._ensure_git_available"), mock.patch(
            "scripts.dashboard_publish._check_staged_files"
        ), mock.patch(
            "scripts.dashboard_publish._run_git",
            side_effect=[
                dashboard_publish.CommandResult(0, "D:/WorkCode/AI_Digest\n"),
                dashboard_publish.CommandResult(0, "main\n"),
                dashboard_publish.CommandResult(0, "git@github.com:Django604/AI_Digest.git\n"),
                dashboard_publish.CommandResult(0, ""),
                dashboard_publish.CommandResult(0, ""),
                dashboard_publish.CommandResult(0, "b" * 40 + "\n"),
            ],
        ), mock.patch(
            "scripts.dashboard_publish._run_command_with_timeout",
            return_value=dashboard_publish.CommandResult(0, "Everything up-to-date\n"),
        ) as push_mock, mock.patch("scripts.dashboard_publish.time.sleep") as sleep_mock:
            actual = dashboard_publish.publish_dashboard(
                skip_rebuild=True,
                push_if_no_changes=True,
                log=logs.append,
            )

        self.assertEqual(actual["publishStatus"], "no_changes")
        self.assertEqual(actual["publishPushAttempted"], "true")
        self.assertEqual(actual["publishCommitSha"], "b" * 40)
        self.assertEqual(actual["deploymentStatus"], "pending")
        self.assertEqual(actual["publishTarget"], "github_pages_and_cloudflare_pages")
        self.assertEqual(actual["publishPagesUrl"], dashboard_publish.PAGES_URL)
        self.assertEqual(actual["publishCloudflarePagesUrl"], dashboard_publish.CLOUDFLARE_PAGES_URL)
        push_mock.assert_called_once()
        sleep_mock.assert_not_called()
        self.assertEqual(push_mock.call_args.args[0], ["git", "push", "origin", "HEAD:main"])
        self.assertTrue(any("checking pending commits" in line for line in logs))

    def test_check_staged_files_allows_monthly_archive_files(self) -> None:
        staged_output = "docs/data/monthly/index.json\ndocs/data/monthly/2026-05/dashboard.json\n"
        with mock.patch(
            "scripts.dashboard_publish._run_git",
            return_value=dashboard_publish.CommandResult(0, staged_output),
        ):
            dashboard_publish._check_staged_files(dashboard_publish.PROJECT_ROOT)

    def test_transient_network_push_failure_is_retried_once(self) -> None:
        for failure in (
            dashboard_publish.CommandResult(128, "ssh: connect to host ssh.github.com port 443: Connection timed out"),
            dashboard_publish.CommandResult(128, "Connection reset by peer"),
            dashboard_publish.CommandResult(128, "Could not resolve hostname github.com"),
            dashboard_publish.CommandResult(-1, "Command timed out after 300 seconds"),
        ):
            with self.subTest(failure=failure), mock.patch(
                "scripts.dashboard_publish._run_command_with_timeout",
                side_effect=[failure, dashboard_publish.CommandResult(0, "Everything up-to-date")],
            ) as push_mock, mock.patch("scripts.dashboard_publish.time.sleep") as sleep_mock:
                dashboard_publish._push_to_remote(
                    repo_root=dashboard_publish.PROJECT_ROOT, remote="origin", branch="main", log=lambda _: None,
                )
                self.assertEqual(push_mock.call_count, 2)
                self.assertEqual(push_mock.call_args_list[0], push_mock.call_args_list[1])
                sleep_mock.assert_called_once_with(2)

    def test_persistent_network_failure_preserves_push_diagnostics(self) -> None:
        failure = dashboard_publish.CommandResult(128, "Connection timed out")
        with mock.patch(
            "scripts.dashboard_publish._run_command_with_timeout", return_value=failure,
        ) as push_mock, mock.patch("scripts.dashboard_publish.time.sleep"):
            with self.assertRaises(dashboard_publish.PublishError) as raised:
                dashboard_publish._push_to_remote(
                    repo_root=dashboard_publish.PROJECT_ROOT, remote="origin", branch="main", log=lambda _: None,
                )
        self.assertEqual(push_mock.call_count, 2)
        self.assertEqual(raised.exception.phase, "push")
        self.assertEqual(raised.exception.output, failure.output)
        self.assertEqual(raised.exception.command, "git push origin HEAD:main")
        self.assertIn("after one retry", str(raised.exception))

    def test_authentication_and_rejected_pushes_are_not_retried(self) -> None:
        for output in (
            "Permission denied (publickey).",
            "Authentication failed for repository",
            "[rejected] HEAD -> main (non-fast-forward)",
            "remote: Repository not found.",
            "Host key verification failed.",
        ):
            with self.subTest(output=output), mock.patch(
                "scripts.dashboard_publish._run_command_with_timeout",
                return_value=dashboard_publish.CommandResult(128, output),
            ) as push_mock, mock.patch("scripts.dashboard_publish.time.sleep") as sleep_mock:
                with self.assertRaises(dashboard_publish.PublishError):
                    dashboard_publish._push_to_remote(
                        repo_root=dashboard_publish.PROJECT_ROOT, remote="origin", branch="main", log=lambda _: None,
                    )
                push_mock.assert_called_once()
                sleep_mock.assert_not_called()

    def test_successful_push_does_not_retry_network_words_in_output(self) -> None:
        self.assertFalse(dashboard_publish._retryable_push(
            dashboard_publish.CommandResult(0, "remote: fixed connection timed out message"),
        ))

    def test_publish_scope_includes_dashboard_target_config(self) -> None:
        self.assertIn("config/dashboard_targets.json", dashboard_publish.PUBLISH_TARGETS)

        with mock.patch(
            "scripts.dashboard_publish._run_git",
            return_value=dashboard_publish.CommandResult(0, "config/dashboard_targets.json\n"),
        ):
            dashboard_publish._check_staged_files(dashboard_publish.PROJECT_ROOT)


if __name__ == "__main__":
    unittest.main()
