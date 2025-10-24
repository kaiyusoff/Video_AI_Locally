// Learn more about Tauri commands at https://tauri.app/v1/guides/features/command
use tauri::api::dialog::blocking::FileDialogBuilder;

#[tauri::command]
fn greet(name: &str) -> String {
    format!("Hello, {}! You've been greeted from Rust!", name)
}

#[tauri::command]
fn select_video_file() -> Result<Option<String>, String> {
    let file_path = FileDialogBuilder::new()
        .add_filter("Video Files", &["mp4", "avi", "mov", "mkv", "webm", "flv", "wmv"])
        .pick_file();
    
    match file_path {
        Some(path) => Ok(Some(path.to_string_lossy().to_string())),
        None => Ok(None),
    }
}

pub fn run() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![greet, select_video_file])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
