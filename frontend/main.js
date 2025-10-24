// 假设当前 URL 是 https://yourapp.com?code=CODE_FROM_WECHAT
const urlParams = new URLSearchParams(window.location.search);
const code = urlParams.get("code");

fetch(`/api/employee/me?code=${code}`)
  .then(res => res.json())
  .then(data => console.log(data));
