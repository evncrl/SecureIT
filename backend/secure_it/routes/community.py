from flask import redirect, request, session, url_for

from secure_it import login_required, make_layout
from database import (
    add_forum_post_comment,
    create_forum_post,
    delete_forum_post,
    get_app_shell_context,
    list_forum_posts,
    toggle_forum_post_like,
    update_forum_post,
)


@login_required
def forum_page():
    email = session.get("user_email", "")
    shell = get_app_shell_context(email)
    error = None
    success = None

    if request.method == "POST":
        action = request.form.get("action", "create")
        post_id = request.form.get("post_id", "")
        content = (request.form.get("content", "") or "").strip()

        if action == "create":
            if not content:
                error = "Write something before posting."
            else:
                create_forum_post(
                    email=email,
                    author_name=session.get("display_name", "Secure-IT Learner"),
                    profile_picture=session.get("profile_picture", ""),
                    content=content,
                )
                return redirect(url_for("forum_page", posted="1"))

        elif action == "update":
            if not post_id:
                error = "Unable to find the post to update."
            elif not content:
                error = "Update text cannot be empty."
            elif update_forum_post(post_id=post_id, email=email, content=content):
                return redirect(url_for("forum_page", updated="1"))
            else:
                error = "You can only edit your own post."

        elif action == "like":
            if not post_id:
                error = "Unable to like this post."
            elif toggle_forum_post_like(post_id=post_id, email=email):
                return redirect(url_for("forum_page", liked="1"))
            else:
                error = "Could not update post like."

        elif action == "comment":
            if not post_id:
                error = "Unable to find the post to comment on."
            elif not content:
                error = "Write a comment before posting."
            elif add_forum_post_comment(
                post_id=post_id,
                email=email,
                author_name=session.get("display_name", "Secure-IT Learner"),
                profile_picture=session.get("profile_picture", ""),
                content=content,
            ):
                return redirect(url_for("forum_page", commented="1"))
            else:
                error = "Unable to submit your comment."

        elif action == "delete":
            if not post_id:
                error = "Unable to find the post to delete."
            elif delete_forum_post(post_id=post_id, email=email):
                return redirect(url_for("forum_page", deleted="1"))
            else:
                error = "You can only delete your own post."

        else:
            error = "Unknown forum action."

    if request.args.get("posted") == "1":
        success = "Your post is live in the forum."
    elif request.args.get("updated") == "1":
        success = "Your post was updated."
    elif request.args.get("liked") == "1":
        success = "Your like has been recorded."
    elif request.args.get("commented") == "1":
        success = "Your comment was added."
    elif request.args.get("deleted") == "1":
        success = "Your post has been deleted."

    edit_id = request.args.get("edit_id", "")
    posts = list_forum_posts(limit=40, viewer_email=email)
    return make_layout(
        "community",
        "Community Forum",
        "Share tips, questions, and challenge highlights with other learners.",
        "community.html",
        **shell,
        posts=posts,
        error=error,
        success=success,
        edit_id=edit_id,
    )
