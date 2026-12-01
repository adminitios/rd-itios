use anyhow::bail;
use std::path::{Path,PathBuf,Component};
type ResultType<T> = anyhow::Result<T>;
pub(crate) fn release_id_from_update_url(update_url: &str) -> ResultType<String> {
    let url = url::Url::parse(update_url)?;
    if url.scheme() != "https" || url.host_str() != Some("rd.itios.ru") {
        bail!(
            "Update URL is not a GitHub HTTPS release URL: {}",
            update_url
        );
    }
    if url_has_explicit_port(update_url)
        || url.port().is_some()
        || !url.username().is_empty()
        || url.password().is_some()
    {
        bail!(
            "Update URL must not contain credentials or an explicit port: {}",
            update_url
        );
    }
    if url.query().is_some() || url.fragment().is_some() {
        bail!(
            "Update URL must not contain query or fragment: {}",
            update_url
        );
    }

    let Some(segments) = url.path_segments() else {
        bail!("Update URL has no path: {}", update_url);
    };
    let segments = segments.collect::<Vec<_>>();
    let release_id = match segments.as_slice() {
        ["updates", "rd-itios", "releases", "tag", release_id] => *release_id,
        ["updates", "rd-itios", "releases", "tag", release_id, ""] => *release_id,
        _ => bail!(
            "Update URL is not a RustDesk release tag URL: {}",
            update_url
        ),
    };
    if release_id.is_empty()
        || release_id == "."
        || release_id == ".."
        || release_id.contains([' ', '/', '\\', '?', '#'])
        || release_id.contains('%')
    {
        bail!("Update URL has no release id: {}", update_url);
    }
    Ok(release_id.to_owned())
}

pub(crate) fn url_has_explicit_port(raw_url: &str) -> bool {
    let Some((_, rest)) = raw_url.split_once("://") else {
        return false;
    };
    let authority = rest
        .split(|c| matches!(c, '/' | '?' | '#'))
        .next()
        .unwrap_or_default();
    let host_port = authority.rsplit('@').next().unwrap_or(authority);
    host_port.rsplit_once(':').is_some()
}


pub fn get_update_download_file_from_url(url: &str) -> Option<PathBuf> {
    let parsed = url::Url::parse(url).ok()?;
    // Check the raw prefix before Url normalizes default ports.
    if !url.starts_with("https://rd.itios.ru/")
        || parsed.scheme() != "https"
        || parsed.host_str() != Some("rd.itios.ru")
        || !parsed.username().is_empty()
        || parsed.password().is_some()
        || parsed.port().is_some()
        || parsed.query().is_some()
        || parsed.fragment().is_some()
    {
        return None;
    }

    let mut segments = parsed.path_segments()?;
    let owner = segments.next()?;
    let repo = segments.next()?;
    let releases = segments.next()?;
    let download = segments.next()?;
    let tag = segments.next()?;
    let filename = segments.next()?;

    if owner != "updates"
        || repo != "rd-itios"
        || releases != "releases"
        || download != "download"
        || tag.is_empty()
        || segments.next().is_some()
        || !is_plain_update_filename(filename)
    {
        return None;
    }

    Some(std::env::temp_dir().join(filename))
}

fn is_plain_update_filename(filename: &str) -> bool {
    if filename.is_empty()
        || filename.contains('/')
        || filename.contains('\\')
        || filename.contains(':')
    {
        return false;
    }

    let mut components = Path::new(filename).components();
    matches!(
        components.next(),
        Some(Component::Normal(name)) if name.to_str() == Some(filename)
    ) && components.next().is_none()
}


#[cfg(test)] mod policy_tests {
use super::*;
#[test] fn accepts_own_release_only() {
 assert_eq!(release_id_from_update_url("https://rd.itios.ru/updates/rd-itios/releases/tag/1.5.1").unwrap(),"1.5.1");
 for s in ["https://github.com/rustdesk/rustdesk/releases/tag/1.5.1", "http://rd.itios.ru/updates/rd-itios/releases/tag/1.5.1", "https://rd.itios.ru.evil.test/updates/rd-itios/releases/tag/1.5.1", "https://user@rd.itios.ru/updates/rd-itios/releases/tag/1.5.1", "https://rd.itios.ru:443/updates/rd-itios/releases/tag/1.5.1", "https://rd.itios.ru/updates/rd-itios/releases/tag/1.5.1?url=evil", "https://rd.itios.ru/updates/rd-itios/releases/tag/1.5.1#evil", "https://rd.itios.ru/other/release/1.5.1"] {
  assert!(release_id_from_update_url(s).is_err(),"accepted {}",s);
 }
}
#[test] fn accepts_own_artifact_only() {
 assert!(get_update_download_file_from_url("https://rd.itios.ru/updates/rd-itios/releases/download/1.5.1/rd.itios-1.5.1-r1-windows-x64.exe").is_some());
 for s in ["https://github.com/rustdesk/rustdesk/releases/download/1.5.1/rustdesk.exe", "https://evil.test/updates/rd-itios/releases/download/1.5.1/rd.itios.exe", "http://rd.itios.ru/updates/rd-itios/releases/download/1.5.1/rd.itios.exe", "https://rd.itios.ru:443/updates/rd-itios/releases/download/1.5.1/rd.itios.exe", "https://rd.itios.ru/updates/rd-itios/releases/download/1.5.1/rd.itios.exe?x=1", "https://rd.itios.ru/updates/other/releases/download/1.5.1/rd.itios.exe", "https://rd.itios.ru/updates/rd-itios/releases/download/1.5.1/path/rd.itios.exe"] {
  assert!(get_update_download_file_from_url(s).is_none(),"accepted {}",s);
 }
}
}
