"""Stream type classes for tap-toggl.

Copyright (c) 2026 Edgar-Ramírez Mondragón
"""

from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING, Any, override

from singer_sdk import typing as th
from singer_sdk.pagination import PageNumberPaginator

from tap_toggl.client import TogglStream

if TYPE_CHECKING:
    from collections.abc import Iterable

    import requests
    from singer_sdk.helpers.types import Context, Record

INTEGRATION_PROPERTIES = (
    th.Property(
        "integration_ext_id",
        th.StringType,
        description=(
            "The external ID of the linked entity in the external system "
            "(e.g. JIRA/SalesForce)"
        ),
    ),
    th.Property(
        "integration_ext_type",
        th.StringType,
        description=(
            "The external type of the linked entity in the external system "
            "(e.g. JIRA/SalesForce)"
        ),
    ),
    th.Property(
        "integration_provider",
        th.StringType,
        description=(
            "The provider (e.g. JIRA/SalesForce) that has an entity linked to this "
            "Toggl Track entity"
        ),
    ),
)


class TogglPageNumberPaginator(PageNumberPaginator):
    """Page number paginator for endpoints that return a plain JSON array."""

    def __init__(self, page_size: int) -> None:
        """Create a new paginator.

        Args:
            page_size: Number of records requested per page.
        """
        super().__init__(start_value=1)
        self.page_size = page_size

    @override
    def has_more(self, response: requests.Response) -> bool:
        """Return whether a full page was received, so there may be more."""
        return len(response.json()) >= self.page_size


class TimeEntries(TogglStream):
    """Entries stream."""

    name = "time_entries"
    path = "/me/time_entries"
    primary_keys = ("id",)
    replication_key = "at"
    supports_since = True
    max_since_age = dt.timedelta(days=90)

    schema = th.PropertiesList(
        th.Property(
            "at",
            th.DateTimeType,
            description="When was last updated",
        ),
        th.Property(
            "billable",
            th.BooleanType,
            description="Whether the time entry is marked as billable",
        ),
        th.Property(
            "description",
            th.StringType,
            description=(
                "Time Entry description, null if not provided at creation/update"
            ),
        ),
        th.Property(
            "duration",
            th.IntegerType,
            description="Time entry duration. For running entries should be negative, preferable -1",  # noqa: E501
        ),
        th.Property(
            "duronly",
            th.BooleanType,
            description=(
                "Used to create a TE with a duration but without a stop time, this field is deprecated for GET endpoints where the value will always be true."  # noqa: E501
            ),
        ),
        th.Property(
            "id",
            th.IntegerType,
            description="Time Entry ID",
        ),
        th.Property(
            "pid",
            th.IntegerType,
            description="Project ID, legacy field",
        ),
        th.Property(
            "project_id",
            th.IntegerType,
            description="Project ID. Can be null if project was not provided or project was later deleted",  # noqa: E501
        ),
        th.Property(
            "server_deleted_at",
            th.DateTimeType,
            description="When was deleted, null if not deleted",
        ),
        th.Property(
            "start",
            th.DateTimeType,
            description="Start time in UTC",
        ),
        th.Property(
            "stop",
            th.DateTimeType,
            description="Stop time in UTC, can be null if it's still running or created with 'duration' and 'duronly' fields",  # noqa: E501
        ),
        th.Property(
            "tag_ids",
            th.ArrayType(th.IntegerType),
            description="Tag IDs, null if tags were not provided or were later deleted",
        ),
        th.Property(
            "tags",
            th.ArrayType(th.StringType),
            description="Tag names, null if tags were not provided or were later deleted",  # noqa: E501
        ),
        th.Property(
            "task_id",
            th.IntegerType,
            description="Task ID. Can be null if task was not provided or project was later deleted",  # noqa: E501
        ),
        th.Property(
            "uid",
            th.IntegerType,
            description="Time Entry creator ID, legacy field",
        ),
        th.Property(
            "user_id",
            th.IntegerType,
            description="Time Entry creator ID",
        ),
        th.Property(
            "workspace_id",
            th.IntegerType,
            description="Workspace ID",
        ),
    ).to_dict()


class Organizations(TogglStream):
    """Organizations stream."""

    name = "organizations"
    path = "/me/organizations"
    primary_keys = ("id",)
    replication_key = "at"

    schema = th.PropertiesList(
        th.Property(
            "admin",
            th.BooleanType,
            description="Whether the requester is an admin of the organization",
        ),
        th.Property(
            "at",
            th.DateTimeType,
            description="Organization's last modification date",
        ),
        th.Property(
            "created_at",
            th.DateTimeType,
            description="Organization's creation date",
        ),
        th.Property(
            "id",
            th.IntegerType,
            description="Organization ID",
        ),
        th.Property(
            "is_multi_workspace_enabled",
            th.BooleanType,
            description="Is true when the organization option is_multi_workspace_enabled is set",  # noqa: E501
        ),
        th.Property(
            "is_unified",
            th.BooleanType,
            description="",
        ),
        th.Property(
            "max_data_retention_days",
            th.IntegerType,
            description="How far back free workspaces in this org can access data.",
        ),
        th.Property(
            "max_workspaces",
            th.IntegerType,
            description="Maximum number of workspaces allowed for the organization",
        ),
        th.Property(
            "name",
            th.StringType,
            description="Organization Name",
        ),
        th.Property(
            "owner",
            th.BooleanType,
            description="Whether the requester is a the owner of the organization",
        ),
        th.Property(
            "payment_methods",
            th.StringType,
            description="Organization's subscription payment methods. Omitted if empty.",  # noqa: E501
        ),
        th.Property(
            "permissions",
            th.StringType,
            description="",
        ),
        th.Property(
            "pricing_plan_id",
            th.IntegerType,
            description="Organization plan ID",
        ),
        th.Property(
            "server_deleted_at",
            th.DateTimeType,
            description="Organization's delete date",
        ),
        th.Property(
            "suspended_at",
            th.StringType,
            description="Whether the organization is currently suspended",
        ),
        th.Property(
            "trial_info",
            th.ObjectType(
                th.Property(
                    "last_pricing_plan_id",
                    th.IntegerType,
                    description="What was the previous plan before the trial",
                ),
                th.Property(
                    "next_payment_date",
                    th.StringType,
                    description="When the trial payment is due",
                ),
                th.Property(
                    "trial",
                    th.BooleanType,
                    description="Whether the organization's subscription is currently on trial",  # noqa: E501
                ),
                th.Property(
                    "trial_available",
                    th.BooleanType,
                    description="When a trial is available for this organization",
                ),
                th.Property(
                    "trial_end_date",
                    th.StringType,
                    description="When the trial ends",
                ),
            ),
        ),
        th.Property(
            "user_count",
            th.IntegerType,
            description="Number of organization users",
        ),
    ).to_dict()

    @override
    def generate_child_contexts(
        self,
        record: Record,
        context: Context | None,
    ) -> Iterable[Context | None]:
        """Generate child contexts only for organizations the user administers.

        Organization users and groups are only available to organization admins.
        """
        if record.get("admin") or record.get("owner"):
            yield {"organization_id": record["id"]}


class OrganizationUsers(TogglStream):
    """Users in an organization."""

    name = "organization_users"
    parent_stream_type = Organizations
    path = "/organizations/{organization_id}/users"
    primary_keys = ("id",)
    state_partitioning_keys = ()
    page_size = 200

    schema = th.PropertiesList(
        th.Property("2fa_enabled", th.BooleanType),
        th.Property(
            "admin",
            th.BooleanType,
            description="Deprecated, use role_id instead",
        ),
        th.Property("avatar_url", th.StringType),
        th.Property("can_edit_email", th.BooleanType),
        th.Property("email", th.StringType),
        th.Property(
            "groups",
            th.ArrayType(
                th.ObjectType(
                    th.Property("group_id", th.IntegerType),
                    th.Property("name", th.StringType),
                ),
            ),
        ),
        th.Property("id", th.IntegerType, description="Organization user ID"),
        th.Property("inactive", th.BooleanType),
        th.Property("invitation_id", th.IntegerType),
        th.Property("joined", th.BooleanType),
        th.Property("name", th.StringType),
        th.Property("organization_id", th.IntegerType),
        th.Property(
            "owner",
            th.BooleanType,
            description="Deprecated, use role_id instead",
        ),
        th.Property("role_id", th.IntegerType),
        th.Property("user_id", th.IntegerType),
        th.Property("workspace_count", th.IntegerType),
        th.Property(
            "workspaces",
            th.ArrayType(
                th.ObjectType(
                    th.Property("active", th.BooleanType),
                    th.Property(
                        "admin",
                        th.BooleanType,
                        description="Deprecated, use role_id instead",
                    ),
                    th.Property("cost", th.NumberType),
                    th.Property("default_currency", th.StringType),
                    th.Property(
                        "groups",
                        th.ArrayType(
                            th.ObjectType(
                                th.Property("group_id", th.IntegerType),
                                th.Property("name", th.StringType),
                            ),
                        ),
                    ),
                    th.Property("inactive", th.BooleanType),
                    th.Property("rate", th.NumberType),
                    th.Property(
                        "role",
                        th.StringType,
                        description="Deprecated, use role_id instead",
                    ),
                    th.Property("role_id", th.IntegerType),
                    th.Property("view_edit_billable_rates", th.BooleanType),
                    th.Property("view_edit_labor_costs", th.BooleanType),
                    th.Property("working_hours", th.NumberType),
                    th.Property("workspace_id", th.IntegerType),
                    th.Property("workspace_name", th.StringType),
                    th.Property("workspace_user_id", th.IntegerType),
                ),
            ),
        ),
    ).to_dict()

    @override
    def get_new_paginator(self) -> TogglPageNumberPaginator:
        """Get a page number paginator."""
        return TogglPageNumberPaginator(page_size=self.page_size)

    @override
    def get_url_params(
        self,
        context: Context | None,
        next_page_token: Any | None,
    ) -> dict[str, Any]:
        """Get URL query parameters for the Toggl API."""
        return {"page": next_page_token or 1, "per_page": self.page_size}


class Groups(TogglStream):
    """Groups in an organization."""

    name = "groups"
    parent_stream_type = Organizations
    path = "/organizations/{organization_id}/groups"
    primary_keys = ("group_id",)
    state_partitioning_keys = ()

    schema = th.PropertiesList(
        th.Property("at", th.DateTimeType, description="Last modification date"),
        th.Property("group_id", th.IntegerType, description="Group ID"),
        th.Property("name", th.StringType, description="Group name"),
        th.Property(
            "organization_id",
            th.IntegerType,
            description="Organization ID",
        ),
        th.Property("permissions", th.ArrayType(th.StringType)),
        th.Property(
            "users",
            th.ArrayType(
                th.ObjectType(
                    th.Property("avatar_url", th.StringType),
                    th.Property("inactive", th.BooleanType),
                    th.Property("joined", th.BooleanType),
                    th.Property("name", th.StringType),
                    th.Property("user_id", th.IntegerType),
                ),
            ),
        ),
        th.Property(
            "workspaces",
            th.ArrayType(th.IntegerType),
            description="IDs of the workspaces the group is assigned to",
        ),
    ).to_dict()

    @override
    def post_process(
        self,
        row: Record,
        context: Context | None = None,
    ) -> Record | None:
        """Add the organization ID to the group record."""
        if context:
            row["organization_id"] = context["organization_id"]
        return row


class Me(TogglStream):
    """The current user."""

    name = "me"
    path = "/me"
    primary_keys = ("id",)
    records_jsonpath = "$"

    schema = th.PropertiesList(
        th.Property("2fa_enabled", th.BooleanType),
        th.Property("at", th.DateTimeType, description="Last modification date"),
        th.Property(
            "authorization_updated_at",
            th.DateTimeType,
            description="When the authorization user session was last updated",
        ),
        th.Property("beginning_of_week", th.IntegerType),
        th.Property("country_id", th.IntegerType),
        th.Property("created_at", th.DateTimeType),
        th.Property("default_workspace_id", th.IntegerType),
        th.Property("email", th.StringType),
        th.Property("fullname", th.StringType),
        th.Property("has_password", th.BooleanType),
        th.Property("id", th.IntegerType, description="User ID"),
        th.Property("image_url", th.StringType),
        th.Property("oauth_providers", th.ArrayType(th.StringType)),
        th.Property("openid_email", th.StringType),
        th.Property("openid_enabled", th.BooleanType),
        th.Property("options", th.ObjectType()),
        th.Property("timezone", th.StringType),
        th.Property("updated_at", th.DateTimeType),
    ).to_dict()


class Workspaces(TogglStream):
    """Workspaces the current user belongs to."""

    name = "workspaces"
    path = "/me/workspaces"
    primary_keys = ("id",)
    replication_key = "at"
    supports_since = True

    schema = th.PropertiesList(
        th.Property("active_project_count", th.IntegerType),
        th.Property(
            "admin",
            th.BooleanType,
            description="Current user is workspace admin. Deprecated",
        ),
        th.Property(
            "at",
            th.DateTimeType,
            description="Timestamp of last workspace change",
        ),
        th.Property(
            "business_ws",
            th.BooleanType,
            description="Workspace on Premium subscription",
        ),
        th.Property(
            "csv_upload",
            th.ObjectType(
                th.Property("at", th.DateTimeType),
                th.Property("log_id", th.IntegerType),
            ),
            description="CSV upload data",
        ),
        th.Property(
            "default_currency",
            th.StringType,
            description="Default currency, premium feature",
        ),
        th.Property(
            "default_hourly_rate",
            th.NumberType,
            description="The default hourly rate, premium feature",
        ),
        th.Property("disable_approvals", th.BooleanType),
        th.Property("disable_expenses", th.BooleanType),
        th.Property("disable_timesheet_view", th.BooleanType),
        th.Property("hide_start_end_times", th.BooleanType),
        th.Property(
            "ical_enabled",
            th.BooleanType,
            description="Calendar integration enabled",
        ),
        th.Property("ical_url", th.StringType, description="URL of calendar"),
        th.Property("id", th.IntegerType, description="Workspace ID"),
        th.Property(
            "last_modified",
            th.DateTimeType,
            description="Last modification of data in the workspace",
        ),
        th.Property(
            "limit_public_project_data",
            th.BooleanType,
            description="Limit public projects data in reports to admins",
        ),
        th.Property("logo_url", th.StringType, description="URL of workspace logo"),
        th.Property(
            "max_data_retention_days",
            th.IntegerType,
            description="How far back free workspaces can access data",
        ),
        th.Property("name", th.StringType, description="Name of the workspace"),
        th.Property("only_admins_may_create_projects", th.BooleanType),
        th.Property("only_admins_may_create_tags", th.BooleanType),
        th.Property("only_admins_see_team_dashboard", th.BooleanType),
        th.Property("organization_id", th.IntegerType, description="Organization ID"),
        th.Property("permissions", th.ArrayType(th.StringType)),
        th.Property(
            "premium",
            th.BooleanType,
            description="Workspace on Starter subscription",
        ),
        th.Property("projects_billable_by_default", th.BooleanType),
        th.Property("projects_enforce_billable", th.BooleanType),
        th.Property("projects_private_by_default", th.BooleanType),
        th.Property(
            "rate_last_updated",
            th.DateTimeType,
            description="Timestamp of last workspace rate update",
        ),
        th.Property("reports_collapse", th.BooleanType),
        th.Property(
            "role",
            th.StringType,
            description="Role of the current user in the workspace",
        ),
        th.Property(
            "rounding",
            th.IntegerType,
            description="Default rounding. 0 - nearest, 1 - round up, -1 - round down",
        ),
        th.Property(
            "rounding_minutes",
            th.IntegerType,
            description="Default rounding in minutes, premium feature",
        ),
        th.Property(
            "suspended_at",
            th.DateTimeType,
            description="Timestamp of suspension",
        ),
        th.Property(
            "te_constraints",
            th.ObjectType(
                th.Property("description_present", th.BooleanType),
                th.Property("max_tags", th.IntegerType),
                th.Property("project_present", th.BooleanType),
                th.Property("tag_present", th.BooleanType),
                th.Property("task_present", th.BooleanType),
                th.Property("time_entry_constraints_enabled", th.BooleanType),
            ),
            description="Time entry constraints setting",
        ),
        th.Property(
            "working_hours_in_minutes",
            th.IntegerType,
            description="Working hours in minutes",
        ),
    ).to_dict()


class Clients(TogglStream):
    """Clients the current user has access to."""

    name = "clients"
    path = "/me/clients"
    primary_keys = ("id",)
    replication_key = "at"
    supports_since = True

    schema = th.PropertiesList(
        th.Property(
            "archived",
            th.BooleanType,
            description="Whether the client is archived",
        ),
        th.Property("at", th.DateTimeType, description="When was the last update"),
        th.Property(
            "creator_id",
            th.IntegerType,
            description="ID of the user who created the client",
        ),
        th.Property(
            "external_reference",
            th.StringType,
            description="Reference to an external entity",
        ),
        th.Property("id", th.IntegerType, description="Client ID"),
        *INTEGRATION_PROPERTIES,
        th.Property("name", th.StringType, description="Name of the client"),
        th.Property("notes", th.StringType),
        th.Property(
            "permissions",
            th.ArrayType(th.StringType),
            description="List of authorization permissions for this client",
        ),
        th.Property("wid", th.IntegerType, description="Workspace ID"),
    ).to_dict()


class Projects(TogglStream):
    """Projects the current user has access to, including archived ones."""

    name = "projects"
    path = "/me/projects"
    primary_keys = ("id",)
    replication_key = "at"
    supports_since = True

    schema = th.PropertiesList(
        th.Property(
            "active",
            th.BooleanType,
            description="Whether the project is active or archived",
        ),
        th.Property("actual_hours", th.IntegerType),
        th.Property("actual_seconds", th.IntegerType),
        th.Property("at", th.DateTimeType, description="Last updated date"),
        th.Property("auto_estimates", th.BooleanType),
        th.Property("billable", th.BooleanType),
        th.Property("can_track_time", th.BooleanType),
        th.Property("cid", th.IntegerType, description="Client ID, legacy field"),
        th.Property("client_id", th.IntegerType, description="Client ID"),
        th.Property("client_name", th.StringType),
        th.Property("color", th.StringType, description="Color"),
        th.Property("created_at", th.DateTimeType, description="Creation date"),
        th.Property("currency", th.StringType),
        th.Property(
            "current_period",
            th.ObjectType(
                th.Property("end_date", th.StringType),
                th.Property("start_date", th.StringType),
            ),
            description="Current project period, premium feature",
        ),
        th.Property("end_date", th.StringType, description="End date"),
        th.Property("estimated_hours", th.IntegerType),
        th.Property("estimated_seconds", th.IntegerType),
        th.Property(
            "external_reference",
            th.StringType,
            description="Reference to an external entity",
        ),
        th.Property(
            "fixed_fee",
            th.NumberType,
            description="Fixed fee, premium feature",
        ),
        th.Property("id", th.IntegerType, description="Project ID"),
        *INTEGRATION_PROPERTIES,
        th.Property(
            "is_private",
            th.BooleanType,
            description="Whether the project is private",
        ),
        th.Property("name", th.StringType, description="Name"),
        th.Property("permissions", th.ArrayType(th.StringType)),
        th.Property("pinned", th.BooleanType),
        th.Property("rate", th.NumberType, description="Hourly rate"),
        th.Property("rate_last_updated", th.DateTimeType),
        th.Property(
            "recurring",
            th.BooleanType,
            description="Whether the project is recurring, premium feature",
        ),
        th.Property(
            "recurring_parameters",
            th.ArrayType(
                th.ObjectType(
                    th.Property(
                        "custom_period",
                        th.IntegerType,
                        description="Custom period, used when 'period' is 'custom'",
                    ),
                    th.Property("estimated_seconds", th.IntegerType),
                    th.Property("parameter_end_date", th.StringType),
                    th.Property("parameter_start_date", th.StringType),
                    th.Property("period", th.StringType),
                    th.Property("project_start_date", th.StringType),
                ),
            ),
            description="Project recurring parameters, premium feature",
        ),
        th.Property("start_date", th.StringType, description="Start date"),
        th.Property(
            "status",
            th.StringType,
            description="Status of the project",
            allowed_values=["upcoming", "active", "ended", "archived", "deleted"],
        ),
        th.Property("template", th.BooleanType),
        th.Property("template_id", th.IntegerType),
        th.Property("wid", th.IntegerType, description="Workspace ID, legacy field"),
        th.Property("workspace_default_currency", th.StringType),
        th.Property("workspace_id", th.IntegerType, description="Workspace ID"),
    ).to_dict()

    @override
    def get_url_params(
        self,
        context: Context | None,
        next_page_token: Any | None,
    ) -> dict[str, Any]:
        """Get URL query parameters for the Toggl API."""
        params = super().get_url_params(context, next_page_token)
        params["include_archived"] = "true"
        return params


class Tags(TogglStream):
    """Tags the current user has access to."""

    name = "tags"
    path = "/me/tags"
    primary_keys = ("id",)
    replication_key = "at"
    supports_since = True

    schema = th.PropertiesList(
        th.Property(
            "at",
            th.DateTimeType,
            description="When was created/last modified",
        ),
        th.Property(
            "creator_id",
            th.IntegerType,
            description="ID of the user who created the tag",
        ),
        th.Property("deleted_at", th.DateTimeType, description="When was deleted"),
        th.Property("id", th.IntegerType, description="Tag ID"),
        *INTEGRATION_PROPERTIES,
        th.Property("name", th.StringType, description="Tag name"),
        th.Property("permissions", th.ArrayType(th.StringType)),
        th.Property("workspace_id", th.IntegerType, description="Workspace ID"),
    ).to_dict()


class Tasks(TogglStream):
    """Tasks from projects the current user participates in, including done ones."""

    name = "tasks"
    path = "/me/tasks"
    primary_keys = ("id",)
    replication_key = "at"
    supports_since = True

    schema = th.PropertiesList(
        th.Property(
            "active",
            th.BooleanType,
            description="False when the task has been done",
        ),
        th.Property(
            "at",
            th.DateTimeType,
            description="When the task was created/last modified",
        ),
        th.Property("avatar_url", th.StringType),
        th.Property("client_id", th.IntegerType),
        th.Property("client_name", th.StringType),
        th.Property("estimated_seconds", th.IntegerType),
        th.Property(
            "external_reference",
            th.StringType,
            description="Reference to an external entity",
        ),
        th.Property("id", th.IntegerType, description="Task ID"),
        *INTEGRATION_PROPERTIES,
        th.Property("name", th.StringType, description="Task name"),
        th.Property("permissions", th.ArrayType(th.StringType)),
        th.Property("project_billable", th.BooleanType),
        th.Property("project_color", th.StringType),
        th.Property("project_id", th.IntegerType, description="Project ID"),
        th.Property("project_is_private", th.BooleanType),
        th.Property("project_name", th.StringType),
        th.Property("rate", th.NumberType, description="Rate for this task"),
        th.Property("rate_last_updated", th.DateTimeType),
        th.Property(
            "recurring",
            th.BooleanType,
            description="Whether this is a recurring task",
        ),
        th.Property("toggl_accounts_id", th.StringType),
        th.Property(
            "tracked_seconds",
            th.IntegerType,
            description="Tracked time. Despite the name, the value is in milliseconds",
        ),
        th.Property("user_account_id", th.IntegerType),
        th.Property("user_id", th.IntegerType),
        th.Property("user_name", th.StringType),
        th.Property("workspace_id", th.IntegerType, description="Workspace ID"),
    ).to_dict()

    @override
    def get_url_params(
        self,
        context: Context | None,
        next_page_token: Any | None,
    ) -> dict[str, Any]:
        """Get URL query parameters for the Toggl API."""
        params = super().get_url_params(context, next_page_token)
        params["include_not_active"] = "true"
        return params
