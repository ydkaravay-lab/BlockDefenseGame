import json
import logging
from typing import Optional
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, Document
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from .repo import JsonRepo
from .parsers import DefenseLogParser, ShapesJsonParser, CsvRunsParser, ParseError
from .analytics import AnalyticsService, AchievementsService
from .keyboards import main_menu_kb, upload_type_kb, watch_kb
from .screens import (
    screen_home, screen_top, screen_stats, screen_achievements, screen_watch, screen_upload_hint
)
router = Router()
class UploadFSM(StatesGroup):
    choose_type = State()
    wait_file = State()
def _get_text_file_name(doc: Document) -> str:
    return (doc.file_name or "").lower()
async def _download_as_text(bot: Bot, doc: Document) -> str:
    f = await bot.get_file(doc.file_id)
    b = await bot.download_file(f.file_path)
    return b.read().decode("utf-8", errors="replace")
async def _show_screen(message: Message, repo: JsonRepo, text: str, kb=None):
    prof = repo.load_user(message.from_user.id)
    if prof.screen_message_id:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=prof.screen_message_id,
                text=text,
                reply_markup=kb,
            )
            return
        except Exception:
            pass
    sent = await message.answer(text, reply_markup=kb)
    prof.screen_message_id = sent.message_id
    repo.save_user(prof)
async def _edit_cb(cb: CallbackQuery, text: str, kb=None):
    await cb.message.edit_text(text, reply_markup=kb)
    await cb.answer()
async def _notify_record_if_needed(bot: Bot, repo: JsonRepo, user_id: int):
    prof = repo.load_user(user_id)
    best = prof.best_run()
    if not best:
        return
    is_new = repo.update_record_if_needed(best.score, user_id)
    if not is_new:
        return
    logging.info(f"NEW_RECORD score={best.score} by user_id={user_id}")
    for uid in repo.list_user_ids():
        u = repo.load_user(uid)
        if not u.watch_records:
            continue
        try:
            await bot.send_message(uid, f"Новый рекорд! score={best.score} (user_id={user_id})")
        except Exception:
            continue
@router.message(Command("start"))
async def cmd_start(message: Message, repo: JsonRepo):
    logging.info(f"start user_id={message.from_user.id}")
    prof = repo.load_user(message.from_user.id)
    await _show_screen(message, repo, screen_home(prof), main_menu_kb())
@router.message(Command("top"))
async def cmd_top(message: Message, repo: JsonRepo):
    analytics = AnalyticsService(repo)
    entries = analytics.leaderboard()
    await _show_screen(message, repo, screen_top(entries), main_menu_kb())
@router.message(Command("stats"))
async def cmd_stats(message: Message, repo: JsonRepo):
    analytics = AnalyticsService(repo)
    prof = repo.load_user(message.from_user.id)
    st = analytics.stats_for(prof)
    await _show_screen(message, repo, screen_stats(st, prof), main_menu_kb())
@router.message(Command("achievements"))
async def cmd_ach(message: Message, repo: JsonRepo):
    prof = repo.load_user(message.from_user.id)
    ach = AchievementsService().get(prof)
    await _show_screen(message, repo, screen_achievements(ach), main_menu_kb())
@router.message(Command("watch"))
async def cmd_watch(message: Message, repo: JsonRepo):
    prof = repo.load_user(message.from_user.id)
    await _show_screen(message, repo, screen_watch(prof.watch_records), watch_kb(prof.watch_records))
@router.message(Command("upload"))
async def cmd_upload(message: Message, state: FSMContext, repo: JsonRepo):
    await state.set_state(UploadFSM.choose_type)
    await _show_screen(message, repo, "⬆️ Upload: выберите тип файла", upload_type_kb())
@router.callback_query(F.data == "menu:home")
async def cb_home(cb: CallbackQuery, repo: JsonRepo):
    prof = repo.load_user(cb.from_user.id)
    await _edit_cb(cb, screen_home(prof), main_menu_kb())
@router.callback_query(F.data == "menu:top")
async def cb_top(cb: CallbackQuery, repo: JsonRepo):
    analytics = AnalyticsService(repo)
    await _edit_cb(cb, screen_top(analytics.leaderboard()), main_menu_kb())
@router.callback_query(F.data == "menu:stats")
async def cb_stats(cb: CallbackQuery, repo: JsonRepo):
    analytics = AnalyticsService(repo)
    prof = repo.load_user(cb.from_user.id)
    await _edit_cb(cb, screen_stats(analytics.stats_for(prof), prof), main_menu_kb())
@router.callback_query(F.data == "menu:ach")
async def cb_ach(cb: CallbackQuery, repo: JsonRepo):
    prof = repo.load_user(cb.from_user.id)
    ach = AchievementsService().get(prof)
    await _edit_cb(cb, screen_achievements(ach), main_menu_kb())
@router.callback_query(F.data == "menu:upload")
async def cb_upload(cb: CallbackQuery, state: FSMContext):
    await state.set_state(UploadFSM.choose_type)
    await _edit_cb(cb, "⬆️ Upload: выберите тип файла", upload_type_kb())
@router.callback_query(F.data == "menu:watch")
async def cb_watch(cb: CallbackQuery, repo: JsonRepo):
    prof = repo.load_user(cb.from_user.id)
    await _edit_cb(cb, screen_watch(prof.watch_records), watch_kb(prof.watch_records))
@router.callback_query(F.data.in_(["watch:on", "watch:off"]))
async def cb_watch_toggle(cb: CallbackQuery, repo: JsonRepo):
    prof = repo.load_user(cb.from_user.id)
    prof.watch_records = (cb.data == "watch:on")
    repo.save_user(prof)
    await _edit_cb(cb, screen_watch(prof.watch_records), watch_kb(prof.watch_records))
@router.callback_query(F.data.startswith("upload:type:"))
async def cb_choose_upload_type(cb: CallbackQuery, state: FSMContext):
    file_type = cb.data.split(":")[-1]  # defense/shapes/csv
    await state.set_state(UploadFSM.wait_file)
    await state.update_data(file_type=file_type)
    await _edit_cb(cb, screen_upload_hint(file_type), None)
@router.message(UploadFSM.wait_file, F.document)
async def upload_document(message: Message, state: FSMContext, repo: JsonRepo):
    data = await state.get_data()
    file_type = data.get("file_type")
    doc = message.document
    try:
        text = await _download_as_text(message.bot, doc)
        prof = repo.load_user(message.from_user.id)
        if file_type == "defense":
            runs = DefenseLogParser().parse(text)
            prof.runs.extend(runs)
            repo.save_user(prof)
            logging.info(f"upload defense.log user_id={prof.user_id} runs={len(runs)}")
            await _notify_record_if_needed(message.bot, repo, prof.user_id)
        elif file_type == "shapes":
            meta = ShapesJsonParser().parse(text)
            prof.shapes_meta = meta
            repo.save_user(prof)
            logging.info(f"upload shapes.json user_id={prof.user_id} shapes={meta.get('shapes_count')}")
        elif file_type == "csv":
            runs = CsvRunsParser().parse(text)
            prof.runs.extend(runs)
            repo.save_user(prof)
            logging.info(f"upload csv user_id={prof.user_id} runs={len(runs)}")
            await _notify_record_if_needed(message.bot, repo, prof.user_id)
        else:
            raise ParseError("Неизвестный тип загрузки.")
        await state.clear()
        prof = repo.load_user(message.from_user.id)
        await _show_screen(message, repo, "✅ Файл принят и обработан.\n\n" + screen_home(prof), main_menu_kb())
    except (ParseError, json.JSONDecodeError, UnicodeDecodeError, ValueError) as e:
        logging.info(f"upload_error user_id={message.from_user.id} err={e}")
        await message.answer(f"❌ Ошибка проверки файла: {e}\nПопробуйте ещё раз через /upload.")
@router.message(UploadFSM.wait_file)
async def upload_wrong_type(message: Message):
    await message.answer("Пришлите файл документом (Document).")