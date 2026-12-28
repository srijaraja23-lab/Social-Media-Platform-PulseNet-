(function () {
  function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(";").shift();
    return "";
  }

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  // AJAX Like / Unlike toggle
  document.addEventListener("submit", async (e) => {
    const form = e.target.closest("form[data-ajax-like]");
    if (!form) return;
    e.preventDefault();

    try {
      const res = await fetch(form.action, {
        method: "POST",
        headers: {
          "X-Requested-With": "XMLHttpRequest",
          "X-CSRFToken": getCookie("csrftoken"),
          Accept: "application/json",
        },
      });
      if (res.redirected) {
        window.location.href = res.url;
        return;
      }
      const data = await res.json();
      if (data.ok) {
        const btn = form.querySelector("button");
        const countEl = form.querySelector("[data-like-count]");
        const iconEl = form.querySelector("[data-like-icon]");
        if (btn) btn.classList.toggle("liked", data.liked);
        if (iconEl) iconEl.innerHTML = data.liked ? "&#9829;" : "&#9825;";
        if (countEl) countEl.textContent = data.likes_count;
      }
    } catch {
      form.submit();
    }
  });

  // AJAX Follow / Unfollow toggle
  document.addEventListener("submit", async (e) => {
    const form = e.target.closest("form[data-ajax-follow]");
    if (!form) return;
    e.preventDefault();

    try {
      const res = await fetch(form.action, {
        method: "POST",
        headers: {
          "X-Requested-With": "XMLHttpRequest",
          "X-CSRFToken": getCookie("csrftoken"),
          Accept: "application/json",
        },
      });
      const data = await res.json();
      if (data.ok) {
        const btn = form.querySelector("button");
        if (btn) {
          btn.textContent = data.following ? "Following" : "Follow";
          btn.classList.toggle("btn-following", data.following);
          btn.classList.toggle("btn-primary", !data.following);
        }
        const followersEl = document.querySelector("[data-followers-count]");
        if (followersEl && form.dataset.updateProfile === "true") {
          followersEl.textContent = data.followers_count;
        }
      }
    } catch {
      form.submit();
    }
  });

  // AJAX Comment creation
  document.addEventListener("submit", async (e) => {
    const form = e.target.closest("form[data-ajax-comment]");
    if (!form) return;
    e.preventDefault();

    const input = form.querySelector('input[name="content"]');
    if (!input || !input.value.trim()) return;

    try {
      const res = await fetch(form.action, {
        method: "POST",
        headers: {
          "X-Requested-With": "XMLHttpRequest",
          "X-CSRFToken": getCookie("csrftoken"),
          Accept: "application/json",
        },
        body: new FormData(form),
      });
      const data = await res.json();
      if (data.ok) {
        const postCard = form.closest("[data-post-card]");
        const list = postCard ? postCard.querySelector("[data-comment-list]") : null;
        if (list) {
          const c = data.comment;
          const avatarHtml = c.avatar_url
            ? `<img src="${escapeHtml(c.avatar_url)}" class="avatar avatar-sm" alt="${escapeHtml(c.author)}">`
            : `<span class="avatar avatar-sm" style="background:${escapeHtml(c.avatar_color)}">${escapeHtml(c.initials)}</span>`;
          const item = document.createElement("div");
          item.className = "comment-item";
          item.innerHTML = `
            <a href="${escapeHtml(c.profile_url)}">${avatarHtml}</a>
            <div class="comment-bubble">
              <div class="comment-head">
                <a href="${escapeHtml(c.profile_url)}"><strong>${escapeHtml(c.display_name)}</strong> <span style="color:var(--muted)">@${escapeHtml(c.author)}</span></a>
                <span style="color:var(--muted)">just now</span>
              </div>
              <div>${escapeHtml(c.content)}</div>
            </div>
          `;
          list.appendChild(item);
        }
        const counter = postCard ? postCard.querySelector("[data-comment-count]") : null;
        if (counter) counter.textContent = data.comments_count;
        input.value = "";
      }
    } catch {
      form.submit();
    }
  });
})();
